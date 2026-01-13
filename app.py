import json
import os
import time
import streamlit as st
from anthropic import Anthropic
from dotenv import load_dotenv
from es_tools import TOOLS_SCHEMA, execute_tool

load_dotenv()

# Delay in seconds to show the running status
TOOL_STATUS_DELAY = 1.5

# Tool display configuration
TOOL_CONFIG = {
    "search_papers": {
        "icon": "🔍",
        "label": "Ricerca papers",
        "param_label": lambda p: f'"{p.get("query", "")}"'
    },
    "filter_by_author": {
        "icon": "👤",
        "label": "Ricerca per autore",
        "param_label": lambda p: f'"{p.get("author_name", "")}"'
    },
    "filter_by_year": {
        "icon": "📅",
        "label": "Ricerca per anno",
        "param_label": lambda p: (
            str(p["year"]) if p.get("year")
            else f'{p.get("year_from", "...")} - {p.get("year_to", "...")}'
        )
    },
    "filter_by_journal": {
        "icon": "📰",
        "label": "Ricerca per journal",
        "param_label": lambda p: f'"{p.get("journal_name", "")}"'
    },
    "get_paper_details": {
        "icon": "📄",
        "label": "Dettagli paper",
        "param_label": lambda p: f'DOI: {p.get("doi", "")}'
    }
}

# Page configuration
st.set_page_config(
    page_title="Scholarly Papers Chatbot",
    page_icon="📚",
    layout="wide"
)

# Initialize Anthropic client
@st.cache_resource
def get_anthropic_client():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        st.error("ANTHROPIC_API_KEY not found. Please set it in your .env file.")
        st.stop()
    return Anthropic(api_key=api_key)


def format_tool_results_preview(result_json: str, tool_name: str) -> str:
    """Format a preview of tool results."""
    try:
        data = json.loads(result_json)
        if isinstance(data, list):
            count = len(data)
            if count == 0:
                return "Nessun risultato trovato"
            return f"Trovati **{count}** paper"
        elif isinstance(data, dict):
            if "error" in data:
                return f"⚠️ {data['error']}"
            return f"Paper: {data.get('title', 'N/A')[:50]}..."
    except json.JSONDecodeError:
        return "Risultato ricevuto"
    return "Risultato ricevuto"


def render_tool_call(tool_name: str, tool_input: dict, result_json: str):
    """Render a tool call with nice formatting."""
    config = TOOL_CONFIG.get(tool_name, {
        "icon": "🔧",
        "label": tool_name,
        "param_label": lambda p: str(p)
    })

    icon = config["icon"]
    label = config["label"]
    param_display = config["param_label"](tool_input)
    preview = format_tool_results_preview(result_json, tool_name)

    # Main tool call display
    with st.expander(f"{icon} **{label}**: {param_display} → {preview}", expanded=False):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Parametri:**")
            st.json(tool_input)

        with col2:
            st.markdown("**Risultati:**")
            try:
                data = json.loads(result_json)
                if isinstance(data, list) and len(data) > 0:
                    for i, paper in enumerate(data[:5]):  # Show max 5
                        st.markdown(f"**{i+1}. {paper.get('title', 'N/A')}**")
                        authors = ", ".join(paper.get("authors", [])[:3])
                        if len(paper.get("authors", [])) > 3:
                            authors += " et al."
                        st.caption(f"👤 {authors} | 📅 {paper.get('year', 'N/A')}")
                    if len(data) > 5:
                        st.caption(f"... e altri {len(data) - 5} risultati")
                elif isinstance(data, dict) and "error" not in data:
                    st.markdown(f"**{data.get('title', 'N/A')}**")
                    st.caption(f"👤 {', '.join(data.get('authors', []))}")
                    st.caption(f"📅 {data.get('year', 'N/A')} | 📰 {data.get('journal', 'N/A')}")
                else:
                    st.json(data)
            except json.JSONDecodeError:
                st.code(result_json)


def process_tool_calls(response, messages):
    """Process tool calls from the assistant response."""
    tool_results = []

    for content_block in response.content:
        if content_block.type == "tool_use":
            tool_name = content_block.name
            tool_input = content_block.input
            tool_use_id = content_block.id

            config = TOOL_CONFIG.get(tool_name, {"icon": "🔧", "label": tool_name, "param_label": lambda p: str(p)})
            param_display = config.get("param_label", lambda p: str(p))(tool_input)

            # Execute the tool with status indicator
            with st.status(
                f"{config['icon']} {config['label']}: {param_display}",
                expanded=True
            ) as status:
                st.markdown("**Esecuzione ricerca...**")

                # Execute tool
                result = execute_tool(tool_name, tool_input)

                # Add delay to show running status
                time.sleep(TOOL_STATUS_DELAY)

                # Show results inside the status
                preview = format_tool_results_preview(result, tool_name)

                # Display results
                try:
                    data = json.loads(result)
                    if isinstance(data, list) and len(data) > 0:
                        st.markdown(f"**{preview}:**")
                        for i, paper in enumerate(data[:5]):
                            authors = ", ".join(paper.get("authors", [])[:3])
                            if len(paper.get("authors", [])) > 3:
                                authors += " et al."
                            st.markdown(f"{i+1}. **{paper.get('title', 'N/A')}**")
                            st.caption(f"   👤 {authors} | 📅 {paper.get('year', 'N/A')}")
                        if len(data) > 5:
                            st.caption(f"   ... e altri {len(data) - 5} risultati")
                    elif isinstance(data, dict) and "error" not in data:
                        st.markdown(f"**{data.get('title', 'N/A')}**")
                        st.caption(f"👤 {', '.join(data.get('authors', []))} | 📅 {data.get('year', 'N/A')}")
                        st.caption(f"📰 {data.get('journal', 'N/A')}")
                    elif isinstance(data, list) and len(data) == 0:
                        st.warning("Nessun risultato trovato")
                    else:
                        st.json(data)
                except json.JSONDecodeError:
                    st.code(result)

                status.update(
                    label=f"{config['icon']} {config['label']}: {param_display} → {preview}",
                    state="complete",
                    expanded=False
                )

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tool_use_id,
                "content": result
            })

    return tool_results


SYSTEM_PROMPT = """You are a helpful research assistant that helps users find scholarly papers and academic works.
You have access to a database of academic papers that you can search using various tools.

When users ask about papers, topics, authors, or journals, use the available tools to search the database.
Present search results in a clear, organized format with titles, authors, years, and relevant details.
If no results are found, suggest alternative search terms or approaches.

Always be helpful and provide context about the papers you find."""


def stream_response(client, messages, text_placeholder):
    """Stream a response from Claude, handling tool use."""
    full_text = ""
    tool_uses = []
    current_tool_input = ""
    current_tool_name = ""
    current_tool_id = ""

    with client.messages.stream(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        tools=TOOLS_SCHEMA,
        messages=messages
    ) as stream:
        for event in stream:
            # Handle text streaming
            if event.type == "content_block_start":
                if event.content_block.type == "text":
                    pass  # Text will come in deltas
                elif event.content_block.type == "tool_use":
                    current_tool_name = event.content_block.name
                    current_tool_id = event.content_block.id
                    current_tool_input = ""

            elif event.type == "content_block_delta":
                if event.delta.type == "text_delta":
                    full_text += event.delta.text
                    text_placeholder.markdown(full_text + "▌")
                elif event.delta.type == "input_json_delta":
                    current_tool_input += event.delta.partial_json

            elif event.type == "content_block_stop":
                if current_tool_name:
                    try:
                        tool_input = json.loads(current_tool_input) if current_tool_input else {}
                    except json.JSONDecodeError:
                        tool_input = {}
                    tool_uses.append({
                        "type": "tool_use",
                        "id": current_tool_id,
                        "name": current_tool_name,
                        "input": tool_input
                    })
                    current_tool_name = ""
                    current_tool_id = ""
                    current_tool_input = ""

        # Get final message for stop_reason
        final_message = stream.get_final_message()

    # Remove cursor
    if full_text:
        text_placeholder.markdown(full_text)

    return full_text, tool_uses, final_message


def get_assistant_response_streaming(client, messages, text_placeholder):
    """Get response from Claude with streaming, handling tool calls."""

    while True:
        full_text, tool_uses, final_message = stream_response(client, messages, text_placeholder)

        # If no tool use, we're done
        if final_message.stop_reason != "tool_use":
            return full_text, messages

        # Build assistant message content
        assistant_content = []
        if full_text:
            assistant_content.append({"type": "text", "text": full_text})
        for tool in tool_uses:
            assistant_content.append(tool)

        messages.append({
            "role": "assistant",
            "content": assistant_content
        })

        # Process tool calls
        tool_results = []
        for tool in tool_uses:
            config = TOOL_CONFIG.get(tool["name"], {"icon": "🔧", "label": tool["name"], "param_label": lambda p: str(p)})
            param_display = config.get("param_label", lambda p: str(p))(tool["input"])

            with st.status(
                f"{config['icon']} {config['label']}: {param_display}",
                expanded=True
            ) as status:
                st.markdown("**Esecuzione ricerca...**")
                result = execute_tool(tool["name"], tool["input"])
                time.sleep(TOOL_STATUS_DELAY)

                preview = format_tool_results_preview(result, tool["name"])

                try:
                    data = json.loads(result)
                    if isinstance(data, list) and len(data) > 0:
                        st.markdown(f"**{preview}:**")
                        for i, paper in enumerate(data[:5]):
                            authors = ", ".join(paper.get("authors", [])[:3])
                            if len(paper.get("authors", [])) > 3:
                                authors += " et al."
                            st.markdown(f"{i+1}. **{paper.get('title', 'N/A')}**")
                            st.caption(f"   👤 {authors} | 📅 {paper.get('year', 'N/A')}")
                        if len(data) > 5:
                            st.caption(f"   ... e altri {len(data) - 5} risultati")
                    elif isinstance(data, dict) and "error" not in data:
                        st.markdown(f"**{data.get('title', 'N/A')}**")
                        st.caption(f"👤 {', '.join(data.get('authors', []))} | 📅 {data.get('year', 'N/A')}")
                        st.caption(f"📰 {data.get('journal', 'N/A')}")
                    elif isinstance(data, list) and len(data) == 0:
                        st.warning("Nessun risultato trovato")
                    else:
                        st.json(data)
                except json.JSONDecodeError:
                    st.code(result)

                status.update(
                    label=f"{config['icon']} {config['label']}: {param_display} → {preview}",
                    state="complete",
                    expanded=False
                )

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tool["id"],
                "content": result
            })

        messages.append({
            "role": "user",
            "content": tool_results
        })

        # Clear placeholder for next response
        text_placeholder.empty()


def main():
    st.title("📚 Scholarly Papers Chatbot")
    st.markdown("Ask me about academic papers, authors, topics, or journals!")

    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Get Anthropic client
    client = get_anthropic_client()

    # Display chat history
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Ask about papers, authors, or topics..."):
        # Add user message to chat history
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Add to API messages
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Get assistant response with streaming
        with st.chat_message("assistant"):
            text_placeholder = st.empty()
            try:
                response_text, updated_messages = get_assistant_response_streaming(
                    client, st.session_state.messages.copy(), text_placeholder
                )
                st.session_state.messages = updated_messages

                # Add to chat history
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": response_text
                })
            except Exception as e:
                st.error(f"Error: {str(e)}")

    # Sidebar with info
    with st.sidebar:
        st.header("ℹ️ About")
        st.markdown("""
        This chatbot helps you search through a database of scholarly papers.

        **Available searches:**
        - Full-text search on titles and abstracts
        - Filter by author
        - Filter by year or year range
        - Filter by journal
        - Get paper details by DOI

        **Example queries:**
        - "Find papers about deep learning"
        - "Show me papers by Maria Garcia"
        - "What papers were published in 2023?"
        - "Find papers in Nature Machine Intelligence"
        """)

        if st.button("Clear Chat"):
            st.session_state.messages = []
            st.session_state.chat_history = []
            st.rerun()


if __name__ == "__main__":
    main()

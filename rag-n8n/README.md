# RAG system in n8n — Telegram over private Google Drive documents

**Status of these files.** No n8n workflow export was present anywhere in the source project tree on this machine. The two JSON files here are a **sanitized reference reconstruction** of the system described for the project, not the original exported workflows. They preserve the node names and execution order described by the author and replace every credential, token, folder ID, chat ID, collection name and URL with an obvious placeholder. Import them into your own n8n instance as a starting point, then reconnect your own credentials.

Architecture diagram: [`architecture.png`](architecture.png) · render source: [`render_architecture.py`](render_architecture.py).

## What the system does

There are two workflows. One fills a vector index; the other answers questions from it.

### 1. Add Data — manual indexing

```mermaid
flowchart LR
    A[Execute Workflow trigger] --> B[Google Drive: Search files and folders]
    B --> C[Download file1]
    C --> D[Default Data Loader]
    D --> E[Qdrant Vector Store: insert]
    F[OpenAI Embeddings] --> E
```

The trigger starts the job. Google Drive searches the configured folder, the matching file is downloaded, the Default Data Loader splits it into chunks, OpenAI Embeddings turns each chunk into a vector, and Qdrant stores them.

### 2. Retrieve Data — Telegram Q&A

```mermaid
flowchart LR
    A[Telegram Trigger] --> B[AI Agent]
    C[Google Gemini Chat Model] --> B
    D[OpenRouter Chat Model] --> B
    E[Simple Memory] --> B
    B --> F[Answer questions with a vector store]
    F --> G[Qdrant Vector Store1]
    H[OpenAI Embeddings1] --> G
    B --> I[Telegram: Send a text message]
```

A Telegram message starts the retrieval workflow. The AI Agent reads the message, keeps recent turns in Simple Memory, uses the vector-store tool to search Qdrant for relevant passages from the private documents, and sends a grounded answer back to the same Telegram chat.

## Placeholders you must replace

| Placeholder | What to put there |
| --- | --- |
| `YOUR_TELEGRAM_BOT_TOKEN` / `YOUR_TELEGRAM_CREDENTIAL_ID` | Your own Telegram bot credential in n8n |
| `YOUR_TELEGRAM_CHAT_ID` | The chat that is allowed to query the bot |
| `YOUR_GOOGLE_DRIVE_FOLDER_ID` | The folder holding your private documents |
| `YOUR_GOOGLE_DRIVE_CREDENTIAL_ID` | Your Google Drive OAuth2 credential in n8n |
| `YOUR_QDRANT_URL` / `YOUR_QDRANT_API_KEY` / `YOUR_QDRANT_CREDENTIAL_ID` | Your Qdrant instance and credential |
| `YOUR_QDRANT_COLLECTION` | The collection the workflows share |
| `YOUR_OPENAI_CREDENTIAL_ID` | Your OpenAI credential for embeddings |
| `YOUR_GEMINI_CREDENTIAL_ID` / `YOUR_OPENROUTER_CREDENTIAL_ID` | Your chat-model credentials in n8n |

No real credential, token, folder ID or Qdrant URL appears in this repository.

## Files

- `add-data.workflow.json` — sanitized Add Data workflow.
- `retrieve-data.workflow.json` — sanitized Retrieve Data workflow.
- `architecture.png` — rendered architecture diagram.
- `render_architecture.py` — regenerates the PNG with the project's orange/dark palette.

## Important limits

- The AI Agent can only answer from passages that were successfully indexed. If a document changes in Google Drive, re-run Add Data.
- Simple Memory keeps short conversation context. It is not a user database.
- The bot answers from private documents. Do not expose it to untrusted chats without access controls.
- These JSON files are reference scaffolds. They have not been executed against a live n8n instance in this repository.

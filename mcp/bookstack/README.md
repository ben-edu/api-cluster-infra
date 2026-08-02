# BookStack MCP Server

A local stdio MCP server for Claude Code that provides read and write access to a BookStack instance via its REST API.

## Configuration

1. Create a BookStack API token:
   - Log into your BookStack instance as an admin.
   - Go to **Settings → API Tokens**.
   - Click "Create New Token".
   - Give it a descriptive name (e.g., "Claude Code MCP").
   - Copy the **Token ID** and **Token Secret** immediately — they are shown only once.

2. Create the environment file:
   - Copy `bookstack.env.example` to `bookstack.env` in the same directory.
   - Fill in the required values:
     - `BOOKSTACK_BASE_URL` – your BookStack instance URL (e.g., `https://bookstack.behnam.fr`).
     - `BOOKSTACK_TOKEN_ID` – the token ID from step 1.
     - `BOOKSTACK_TOKEN_SECRET` – the token secret from step 1.
   - Optional settings:
     - `BOOKSTACK_VERIFY_TLS` – set to `false` only if using a self‑signed certificate without a custom CA bundle (default `true`).
     - `BOOKSTACK_CA_BUNDLE` – path to a custom CA bundle file (PEM format).
     - `BOOKSTACK_TIMEOUT` – API request timeout in seconds (default `60`).

3. Install dependencies:
   ```bash
   cd mcp/bookstack
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

4. Register the MCP server in `.mcp.json` (already done).

## Available Tools

### Read‑only tools

- `list_shelves()` – list all shelves.
- `list_books()` – list all books.
- `list_chapters()` – list all chapters.
- `list_pages()` – list all pages.
- `get_shelf(shelf_id)` – get details of a specific shelf.
- `get_book(book_id)` – get details of a specific book.
- `get_chapter(chapter_id)` – get details of a specific chapter.
- `get_page(page_id)` – get details of a specific page.
- `search_content(query, count=20)` – search across shelves, books, chapters, and pages.

### Write tools

- `create_shelf(name, description, tags)` – create a new shelf.
- `create_book(name, description, shelf_id, tags)` – create a new book (optionally in a shelf).
- `create_chapter(name, description, book_id, tags)` – create a new chapter (in a book).
- `create_page(title, content, book_id, chapter_id, tags, html)` – create a new page (optionally in a chapter).
- `update_shelf(shelf_id, name, description, tags)` – update an existing shelf.
- `update_book(book_id, name, description, shelf_id, tags)` – update an existing book.
- `update_chapter(chapter_id, name, description, tags)` – update an existing chapter.
- `update_page(page_id, title, content, tags, html)` – update an existing page.
- `move_page_to_chapter(page_id, chapter_id)` – move a page into a different chapter.
- `move_chapter_to_book(chapter_id, book_id)` – move a chapter into a different book.

### Destructive tools

**No destructive tools (delete/archive) are implemented by default.**  
If you need deletion capabilities, you can extend the server with separate tools that are clearly marked as destructive and require explicit approval.

## Usage

Once the server is registered and the environment file is populated, Claude Code will automatically discover the tools. You can then ask Claude to:

- Read existing documentation (pages, chapters, books, shelves).
- Create new pages for project notes, runbooks, or infrastructure documentation.
- Reorganize content by moving pages between chapters or chapters between books.
- Search for specific topics across all content.

## Testing

After setting up, you can verify the server works:

1. Start the server manually:
   ```bash
   cd mcp/bookstack
   source .venv/bin/activate
   python server.py
   ```
   It should start without errors and wait for stdio input.

2. Check that Claude Code sees the tools:
   - In Claude Code, run a command that lists MCP tools (depends on your interface).

3. Test a read operation:
   - Ask Claude to list shelves or search for a test query.

4. Test a write operation safely:
   - Ask Claude to create a test page in a sandbox book (or use an existing test book).

## API Notes

- The server uses the official BookStack REST API (v1).
- All write operations are performed with the token you provide; ensure the token has sufficient permissions (admin‑level recommended).
- The server respects the `BOOKSTACK_VERIFY_TLS` and `BOOKSTACK_CA_BUNDLE` settings for secure connections.
- If an API call fails, the tool returns a clear error containing the HTTP status code and the BookStack error message.

## Security

- The `bookstack.env` file contains sensitive credentials and is excluded from git (via `.gitignore`).
- Never commit the `bookstack.env` file.
- Use a token with the minimal required permissions (e.g., if you only need read access, create a read‑only token).
- Keep your BookStack instance protected by HTTPS and strong authentication.
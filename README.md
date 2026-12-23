# AI Chess Master (Vercel edition)

FastAPI backend, HTML/CSS/JavaScript frontend. The engine in `chess_engine.py` comes from the Streamlit app.

## Structure
    app.py                API routes
    chess_engine.py       evaluation, Minimax with Alpha-Beta, assistant
    public/index.html     page and learning centre
    public/style.css      theme and responsive layout
    public/app.js         board and game controls
    tests/test_app.py     backend tests
    requirements.txt      production dependencies
    requirements-dev.txt  local run and test dependencies
    vercel.json           function time limit
    .python-version       Python 3.12

## Run and test locally
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements-dev.txt
    python -m pytest
    uvicorn app:app --reload         # open http://localhost:8000

## Deploy with GitHub
1. Create a GitHub repository and upload the contents of this folder, so `app.py` is at the top level.
2. At https://vercel.com choose Add New, then Project, and import the repository.
3. Keep the detected settings (no build command, no environment variables) and click Deploy.

## Or deploy with the CLI
    npm i -g vercel
    vercel login
    vercel --prod

## Notes
- The game lives in the browser tab; refreshing starts a new one.
- Claimable draws (threefold, fifty-move) end the game automatically.

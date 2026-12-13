# BriefReady - Agent Development Notes

## Project Structure
```
BriefReady/
├── backend/              # FastAPI Python backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI app entry point
│   │   ├── schemas/         # Pydantic request/response models
│   │   ├── services/        # AI service integrations
│   │   ├── prompts/         # Prompt templates
│   │   ├── validators/      # Deterministic validation logic
│   │   └── routes/          # API route handlers
│   ├── tests/               # Pytest and Playwright tests
│   ├── requirements.txt
│   └── .env.example
├── frontend/               # React + Vite + TypeScript + Tailwind
│   ├── src/
│   │   ├── components/      # UI components
│   │   ├── pages/           # Page components
│   │   ├── services/        # API client services
│   │   ├── hooks/           # Custom React hooks
│   │   └── styles/          # Tailwind config
│   ├── index.html
│   └── package.json
├── docs/                   # Architecture and API documentation
│   ├── architecture.md
│   ├── api-contract.md
│   └── test-cases.md
├── .env.example            # Environment variable examples
├── .gitignore              # Git ignore rules
├── README.md
└── AGENTS.md
# Contributing

## Setup

Follow the README quick start for API and UI.

## Checks before opening a PR

```powershell
cd backend
python -m pytest -q

cd ..\frontend
npm run build
npm run test:e2e
```

Start the API on `127.0.0.1:8010` before e2e.

## Structure

Keep HTTP thin. Put rules in use cases. Persist through repository ports. Prefer fixture/config changes over hardcoded domain lists.

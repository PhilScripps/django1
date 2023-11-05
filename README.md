# DeFi Backend (Django)

This repository bootstraps a modular Django backend for a DeFi platform.

## Modules
- lending: Collateralized lending primitives
- dex: AMM DEX endpoints
- liquidity: Pools and incentives
- aggregator: Yield aggregation helpers
- stablecoin: Over-collateralized stablecoin primitives
- derivatives: Derivatives primitives
- governance: DAO governance endpoints

## Development Timeline (simulated)
- Initialization (Dec 2022 – Mar 2023)
- Core functionality (Feb 2023 – Nov 2023)
- Tests and optimizations (Mar 2023 – Oct 2023)
- Docs and finalization (Nov 2023)

## Quickstart
```bash
python3 -m venv venv
. venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Healthcheck
GET / returns `{ "status": "ok" }`.

## License
See LICENSE.

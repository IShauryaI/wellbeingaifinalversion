# Wellbeing Platform

[![Tests](https://github.com/IShauryaI/wellbeingaifinalversion/actions/workflows/test.yml/badge.svg)](https://github.com/IShauryaI/wellbeingaifinalversion/actions/workflows/test.yml)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Django 5](https://img.shields.io/badge/Django-5-092E20?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![React 18](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)

A health website that shows what helped other patients. You describe how you feel in your own words, and a trained model finds the closest conditions and the medicines patients rated well for them.

> This is a student project, not medical advice. Ask a doctor or pharmacist before you take, change or stop any medicine.

## Screenshots

| | |
| --- | --- |
| ![The welcome page](docs/screenshots/welcome.png)<br>The welcome page | ![Results for "I have trouble falling asleep and I wake up at 3am every night"](docs/screenshots/results.png)<br>Results for "I have trouble falling asleep and I wake up at 3am every night" |

## Results

Measured on patient reviews the model never saw during training.

| What was measured | Result |
| --- | --- |
| Correct condition in the top 3, out of 60 conditions | **88.0%** |
| Correct condition as the first answer | 73.0% |
| Always guessing the most common condition | 18.8% |
| Typical time to answer one request on a laptop | 1 ms |

Medicine names are removed from the text before training and testing. Without this step the model could read the answer from a medicine name instead of learning from the description. Copies of the same review are also removed, because the same text often appears under a brand name and a generic name.

The test uses reviews, which are longer than what most people type. In a small check with 24 short descriptions written for this project, an earlier version of the model covered 23 of the conditions and found 21 of them.

## How it works

```mermaid
graph LR
    A[React website] -->|sign up, log in, reviews| B[Accounts service, Django]
    B --> C[(PostgreSQL)]
    A -->|description and token| D[Recommender, FastAPI]
    D --> E[Trained text model]
```

- **Accounts service (Django):** handles accounts, company profiles and medicine reviews. It gives each person a signed token (JWT) that lasts one hour.
- **Recommender (FastAPI):** checks the token, reads the description and returns three conditions with medicines. It never saves what people type.
- **Two roles:** patients can write reviews and ask for suggestions. Company accounts can read reviews but never see who wrote them.

### Safety rules

- Words such as "chest pain" or "overdose" show an emergency message and no medicines.
- Medicines with a high risk of addiction are never listed.
- Seven needs, such as strong pain and opioid dependence, tell the person to see a doctor instead.
- Medicines the person is allergic to are left out when the name matches.
- No doses are shown.

## Run it

You need Docker and Node.js 20 or newer.

```bash
cp .env.example .env      # then fill in the three values
docker compose up --build
```

In a second terminal:

```bash
npm install
npm run dev               # opens on http://localhost:8080
```

## Test it

```bash
pip install -r services/accounts/requirements.txt -r services/recommender/requirements-dev.txt
export DJANGO_SECRET_KEY=test JWT_SECRET=a-long-test-value-of-at-least-32-letters

cd services/recommender && python -m pytest
cd ../accounts && python manage.py test
```

GitHub also starts the full system with Docker and PostgreSQL on every pull request.

## Train the model again

The data is the UCI Drug Review dataset, collected from Drugs.com. It is not included here. Only the trained weights and totals for each medicine are stored.

```bash
cd services/recommender
python train.py train.jsonl test.jsonl
```

## Limits

- Reviews come from people who chose to write one, so ratings do not prove that a medicine works.
- The model knows 60 conditions. It cannot say that a problem is outside that list.
- The skincare and vitamin pages use fixed rules, not a trained model.
- The reviews shown on the review page are examples.

## Folders

| Folder | What is inside |
| --- | --- |
| `src` | React website |
| `services/recommender` | Text model, training script and FastAPI service |
| `services/accounts` | Django accounts and reviews |
| `legacy-flask-backend` | The first backend, kept for reference and no longer used |

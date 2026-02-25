#!/bin/bash
nanobot-start &
cd /home/gabriel-melo/nanobot-dashboard
source .venv/bin/activate
streamlit run app.py

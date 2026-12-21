#!/bin/bash

echo "Démarrage SmartCTRL..."

cd "$(dirname "$0")/../python"
exec ./venv/bin/python -m smartctrl

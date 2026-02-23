#!/usr/bin/env bash
# exit on error
set -o errexit

# Install wkhtmltopdf for PDF reports
apt-get update && apt-get install -y wkhtmltopdf

pip install -r requirements.txt
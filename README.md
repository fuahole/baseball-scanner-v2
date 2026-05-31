# Baseball Scanner V2

Self-hosted baseball card scanner and catalog system.

## Features

- Front and back card capture
- OCR extraction
- Duplicate detection
- Thumbnail generation
- Collection browser
- AI-assisted OCR fallback using Ollama + LLaVA
- Docker deployment

## Requirements

- Ubuntu 22.04+
- Docker
- Docker Compose
- 4GB+ RAM recommended

## Installation

```bash
git clone https://github.com/YOURNAME/baseball-scanner-v2.git
cd baseball-scanner-v2
chmod +x install.sh
./install.sh
```

Open:

http://SERVER-IP

## Updating

```bash
./update.sh
```

## Backups

```bash
./backup.sh
```

Backups are stored in:

backups/

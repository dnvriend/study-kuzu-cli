#!/bin/bash
docker run -p 8000:8000 \
           -v .:/database \
           -e KUZU_FILE=kuzu_db \
           --rm kuzudb/explorer:latest

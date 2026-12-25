#!/bin/bash
set -e; mkdir -p ~/.local/bin; cp ../bin/island-* ~/.local/bin/; chmod +x ~/.local/bin/island-*; echo "Installed. Add ~/.local/bin to PATH."

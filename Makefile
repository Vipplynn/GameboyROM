# 1. Path to your GBDK installation
export GBDK = /home/christian/tools/gbdk/

# 2. Tools
CC = $(GBDK)bin/lcc
PYTHON = python3

# 3. Directory Structure
SRCDIR = src
OBJDIR = obj
INCDIR = include
ASSETDIR = assets
BINDIR = bin
TOOLS = tools

# 4. Project Files
PROJECT_NAME = pulse_width
C_FILES = $(SRCDIR)/main.c
# Generated headers that main.c depends on
GEN_HEADERS = $(INCDIR)/player.h $(INCDIR)/level1.h
TARGET = $(BINDIR)/$(PROJECT_NAME).gb

# 5. Build Rules
all: prepare $(GEN_HEADERS) $(TARGET)

# Logic: Generate placeholder image if it's missing to avoid PIL Errors
$(ASSETDIR)/player.png:
	@mkdir -p $(ASSETDIR)
	@$(PYTHON) -c "from PIL import Image; Image.new('RGB', (128, 128), 'white').save('$@')"
	@echo "Created placeholder asset: $@"

# Logic: Asset Pipeline (PNG -> 2bpp Header)
$(INCDIR)/player.h: $(ASSETDIR)/player.png $(TOOLS)/png_to_gb.py
	$(PYTHON) $(TOOLS)/png_to_gb.py $< $@

# Logic: Map Pipeline (JSON -> LZSS Header)
$(INCDIR)/level1.h: $(ASSETDIR)/level1.json $(TOOLS)/map_packer.py
	$(PYTHON) $(TOOLS)/map_packer.py $< $@

# Create necessary directories
prepare:
	@mkdir -p $(OBJDIR) $(BINDIR) $(INCDIR)

# Logic: Compile the ROM (Depends on the generated headers)
$(TARGET): $(C_FILES) $(GEN_HEADERS)
	$(CC) -I$(INCDIR) -Wl-m -Wl-j -o $(TARGET) $(C_FILES)

# Cleanup
clean:
	rm -rf $(OBJDIR) $(BINDIR)
	rm -f $(INCDIR)/*.h

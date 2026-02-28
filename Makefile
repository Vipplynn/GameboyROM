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

# 4. Project Files
PROJECT_NAME = my_game
C_FILES = $(SRCDIR)/main.c
# This automatically creates the output filename in the bin folder
TARGET = $(BINDIR)/$(PROJECT_NAME).gb

# 5. Build Rules
all: prepare $(TARGET)

# Create necessary directories if they don't exist
prepare:
	mkdir -p $(OBJDIR) $(BINDIR)

# Logic: Compile the ROM
# -I$(INCDIR) tells the compiler to look in your new include folder
$(TARGET): $(C_FILES)
	$(CC) -I$(INCDIR) -o $(TARGET) $(C_FILES)

# Logic: Cleanup build artifacts
clean:
	rm -rf $(OBJDIR) $(BINDIR)
	rm -f *.o *.ihx *.lst *.map *.noi *.rel *.sym

# 1. Path to your GBDK installation
export GBDK = /home/christian/tools/gbdk/

# 2. Tools
CC = $(GBDK)bin/lcc

# 3. Project Files
PROJECT_NAME = my_game
C_FILES = main.c

# 4. Build Rules
all: $(PROJECT_NAME).gb

# Logic: Compile the ROM (no assets yet)
$(PROJECT_NAME).gb: $(C_FILES)
	$(CC) -Wa-l -Wl-m -Wl-j -DUSE_SFR_FOR_REG -I/home/christian/tools/gbdk/include -o $(PROJECT_NAME).gb $(C_FILES)
# Logic: Cleanup build artifacts
clean:
	rm -f *.o *.gb *.ihx *.lst *.map *.noi *.rel *.sym

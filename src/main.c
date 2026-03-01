#include <gb/gb.h>
#include "../include/player.h"
#include "../include/level1.h"

unsigned char sliding_window[1024];
uint16_t window_ptr = 0;
const unsigned char *data_ptr = level1;

void load_compressed_map(const unsigned char *source, uint16_t length) {
    const unsigned char *ptr = source;
    const unsigned char *end = source + length;
    
    uint8_t dest_x = 0;
    uint8_t dest_y = 0;

    while (ptr < end) {
        uint8_t flags = *ptr++; // Read the 8-bit instruction flag
        
        for (uint8_t i = 0; i < 8 && ptr < end; i++) {
            if (flags & (1 << i)) {
                // LITERAL: Copy 1 byte directly
                uint8_t tile = *ptr++;
                set_bkg_tile_xy(dest_x, dest_y, tile);
                
                // Update History
                sliding_window[window_ptr] = tile;
                window_ptr = (window_ptr + 1) & 1023; // Efficient 1024 wrap
                
                // Advance Cursor
                if (++dest_x == 20) { dest_x = 0; dest_y++; }
            } else {
                // REFERENCE: Copy from history
                uint16_t token = (*ptr << 8) | *(ptr + 1);
                ptr += 2;
                
                uint8_t  len = (token >> 12) & 0x0F;
                uint16_t off = token & 0x0FFF;

                for (uint8_t j = 0; j < len; j++) {
                    uint16_t read_idx = (window_ptr - off + 1024) & 1023;
                    uint8_t hist_tile = sliding_window[read_idx];
                    
                    set_bkg_tile_xy(dest_x, dest_y, hist_tile);
                    
                    sliding_window[window_ptr] = hist_tile;
                    window_ptr = (window_ptr + 1) & 1023;
                    
                    if (++dest_x == 20) { dest_x = 0; dest_y++; }
                }
            }
        }
    }
}

int main(void) {
    // We use GBDK's native 'puts' instead of 'printf' 
    // to avoid standard library header conflicts.
    
    uint8_t player_x = 80;
    uint8_t player_y = 72;
    uint8_t input;

    DISPLAY_OFF;
    set_bkg_data(0,255,player_tiles);

    load_compressed_map(level1, LEVEL1_LEN);
    set_sprite_tile(0,1);
    

    SHOW_BKG;
    SHOW_SPRITES;
    DISPLAY_ON;
    while(1) {
        input = joypad();

        if (input & J_RIGHT){
            player_x++;
        }
        if (input & J_LEFT){
            player_x--;
        }
        if (input & J_A){

        }
        if (input & J_UP){
            player_y--;
        }
        if (input & J_DOWN){
            player_y++;
        }

        move_sprite(0, player_x, player_y);
        // Essential: Keeps your game synced with the screen hardware.
        wait_vbl_done();
        
    }
}

#include <gb/gb.h>

int main(void) {
    // We use GBDK's native 'puts' instead of 'printf' 
    // to avoid standard library header conflicts.

    while(1) {
        // Essential: Keeps your game synced with the screen hardware.
        wait_vbl_done();
        int x; 
    }
}

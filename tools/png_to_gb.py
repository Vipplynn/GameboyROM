import os
from PIL import Image

# Configuration
folder = "assets"
output_path = "include/player.h"
var_name = "player_tiles"
final_gb_data = []

# Global stats for debugging
stats = {0: 0, 1: 0, 2: 0, 3: 0}

def _2bp_conversion(tile):
    """Converts an 8x8 tile to 16 bytes of Game Boy 2bpp data."""
    tile_bytes = []
    for y in range(8):
        low_byte = 0
        high_byte = 0
        for x in range(8):
            r, g, b = tile.getpixel((x, y))
            
            # Logic: Luminance formula for better human eye perception
            # This helps distinguish between the blues, greens, and browns.
            brightness = (0.299 * r + 0.587 * g + 0.114 * b)

            # Fine-tuned thresholds for the Greenlands colors
            if brightness > 210:
                color = 0  # White (Sky/Clouds)
            elif brightness > 140:
                color = 1  # Light Gray (Grass/Water)
            elif brightness > 75:
                color = 2  # Dark Gray (Wood/Dirt)
            else:
                color = 3  # Black (Outlines/Shadows)

            stats[color] += 1

            # Bit-Plane Logic
            if color & 1:
                low_byte |= (1 << (7 - x))
            if color & 2:
                high_byte |= (1 << (7 - x))

        tile_bytes.append(low_byte)
        tile_bytes.append(high_byte)
    return tile_bytes

# --- Main Processing Loop ---
if __name__ == "__main__":
    os.makedirs("include", exist_ok=True)
    
    target_file = os.path.join(folder, "player.png")
    if not os.path.exists(target_file):
        print(f"Error: Could not find {target_file}")
    else:
        img = Image.open(target_file).convert("RGB")
        width, height = img.size

        # Process in 8x8 chunks
        for tile_y in range(height // 8):
            for tile_x in range(width // 8):
                left, top = tile_x * 8, tile_y * 8
                tile = img.crop((left, top, left + 8, top + 8))
                final_gb_data.extend(_2bp_conversion(tile))

        # --- Final Write ---
        with open(output_path, "w") as f:
            f.write(f"// Generated 2bpp data from {target_file}\n")
            f.write(f"const unsigned char {var_name}[] = {{\n    ")
            for i, byte in enumerate(final_gb_data):
                f.write(f"0x{byte:02x}, ")
                if (i + 1) % 16 == 0: 
                    f.write("\n    ")
            f.write("\n};\n")

        print(f"Success! Created {output_path}")
        print(f"Color distribution: 0(W):{stats[0]}, 1(LG):{stats[1]}, 2(DG):{stats[2]}, 3(B):{stats[3]}")

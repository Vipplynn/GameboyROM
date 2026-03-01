import json
import sys
import os

def find_best_match(data, current_index, window_size=1024):
    """Searches history for the longest sequence matching the future."""
    best_len = 0
    best_offset = 0
    start_of_window = max(0, current_index - window_size)
    
    for start in range(start_of_window, current_index):
        length = 0
        while (current_index + length < len(data) and 
               data[start + length] == data[current_index + length] and 
               length < 15): # 4-bit limit
            length += 1
            
        if length > best_len:
            best_len = length
            best_offset = current_index - start
            
    return best_offset, best_len

def lzss_encode(data):
    """Packs data into blocks: 1 Flag Byte followed by 8 Items."""
    i = 0
    output = []
    
    while i < len(data):
        flag_byte = 0
        block_data = []
        
        for bit in range(8):
            if i >= len(data): break
            
            offset, length = find_best_match(data, i)
            
            if length >= 3:
                # Reference (Flag Bit = 0)
                # Pack: 4 bits length, 12 bits offset into 2 bytes
                token = ((length & 0xF) << 12) | (offset & 0xFFF)
                block_data.append((token >> 8) & 0xFF)
                block_data.append(token & 0xFF)
                i += length
            else:
                # Literal (Flag Bit = 1)
                flag_byte |= (1 << bit)
                block_data.append(data[i])
                i += 1
        
        output.append(flag_byte)
        output.extend(block_data)
        
    return output

def pack_map(input_json, output_h):
    # 1. Read JSON
    with open(input_json, "r") as f:
        tiled_data = json.load(f)

    # 2. Extract and Normalize IDs
    raw_data = tiled_data["layers"][0]["data"]
    # Ensure ID 0 (Empty) maps to your first tile
    gb_data = [max(0, i - 1) for i in raw_data]

    # 3. Compress
    compressed = lzss_encode(gb_data)

    # 4. Export to C Header
    var_name = os.path.basename(input_json).split('.')[0]
    with open(output_h, "w") as f:
        f.write(f"// LZSS Compressed Map: {var_name}\n")
        f.write(f"#define {var_name.upper()}_LEN {len(compressed)}\n")
        f.write(f"const unsigned char {var_name}[] = {{\n    ")
        
        for i, byte in enumerate(compressed):
            f.write(f"0x{byte:02x}, ")
            if (i + 1) % 12 == 0:
                f.write("\n    ")
        
        f.write("\n};\n")

if __name__ == "__main__":
    if len(sys.argv) == 3:
        pack_map(sys.argv[1], sys.argv[2])
    else:
        print("Usage: python3 map_packer.py <input.json> <output.h>")

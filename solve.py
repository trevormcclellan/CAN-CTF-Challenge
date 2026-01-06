import re

def parse_can_dump(file_path):
    vin_data = []
    pattern = r'\((\d+\.\d+)\) can\d+ (\w{3})#(\w+)'

    with open(file_path, 'r') as f:
        for line in f:
            match = re.search(pattern, line)
            if match:
                timestamp = float(match.group(1))
                can_id = match.group(2)
                data = match.group(3)

                if can_id == '7E8':
                    data_bytes = [data[i:i+2] for i in range(0, len(data), 2)]
                    
                    # Only take VIN-relevant bytes, skipping first byte as needed
                    if data_bytes[0] == '10':
                        vin_data = data_bytes[5:]  # Start after first 5 bytes
                    elif data_bytes[0] in ['21', '22']: # Multi-frame VIN continuation bytes
                        vin_data.extend(data_bytes[1:])

                    if len(vin_data) >= 17:
                        vin_chars = ''.join([chr(int(byte, 16)) for byte in vin_data[:17]])
                        return vin_chars

    return "VIN not found in log."

# Run the parser on a file
file_path = 'candump_converted.log'
vin = parse_can_dump(file_path)
print("Extracted VIN:", vin)

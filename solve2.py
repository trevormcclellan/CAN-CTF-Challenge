import cantools
import re

# Load the DBC file
dbc_file = "hyundai_cluster.dbc"
database = cantools.database.load_file(dbc_file)

# Define the CAN ID we are interested in (decimal form of 0x05B0)
target_can_id = 1456  # "CLU12"

# Regular expression to match candump lines
candump_regex = re.compile(r'^\((\d+\.\d+)\)\s+can\d+\s+([0-9A-Fa-f]{3,8})#([0-9A-Fa-f]*)$')

# Open and process the candump log
candump_file = "candump.log"

decoded_messages = []

with open(candump_file, "r") as f:
    for line in f:
        match = candump_regex.match(line.strip())
        if match:
            timestamp, can_id_hex, data_hex = match.groups()
            can_id = int(can_id_hex, 16)  # Convert hex CAN ID to decimal
            if can_id == target_can_id:
                # Convert hex data to bytes
                data_bytes = bytes.fromhex(data_hex)
                
                # Decode the message using the DBC
                try:
                    decoded_message = database.decode_message(can_id, data_bytes)
                    decoded_messages.append((timestamp, decoded_message))
                except Exception as e:
                    print(f"Error decoding CAN message (ID: {can_id}): {e}")

# Output the decoded messages with units
for timestamp, message in decoded_messages:
    print(f"Timestamp: {timestamp}")
    for signal_name, value in message.items():
        # Get the signal definition to extract units
        signal = database.get_message_by_frame_id(target_can_id).get_signal_by_name(signal_name)
        unit = signal.unit or ""  # Retrieve units, if available
        print(f"  {signal_name}: {value} {unit}")
    print()

# You CAN Do It
Level: Medium

Description:
```
Here is a dump of CAN traffic from a car while a diagnostic scanner was plugged into the OBD-II port. The OBD-II scanner requested some information from the car, including the VIN number. Some data was not requested by the scanner, but is constantly being sent on the CAN bus, like the car's odometer reading. You will need the attached dbc file to solve number 2.

1. What is the VIN number of the car this CAN traffic was captured from?
2. How many miles were on the car when this capture took place? (Round to the nearest whole number in miles) 

Flag format: The VIN number followed by the number of MILES on the car rounded to the nearest whole number, sepatated by an underscore `byuctf{vin_miles}`

[hyundai_cluster.dbc]
```

## Writeup
1. You need to understand how OBD-II PIDs are structured to solve the first question. These are standard across all cars that use OBD-II. The scanner requests the VIN by sending a packet with the data `02 09 02 00 00 00 00 00` to the OBD-II broadcast address (CAN id `0x7DF`).
- The ID `0x7DF` is the standard OBD2 broadcast address.
- The first byte (`0x02`) indicates the number of additional data bytes.
- The second byte (`0x09`) is the mode, which corresponds to requesting vehicle information.
- The third byte (`0x02`) is the Parameter ID (PID) for the VIN.

The response will come from the CAN id `0x7E8`. Because a VIN is 17 characters, it will not fit in one CAN frame. This means that the ISO 15765-2 protocol will be used, which allows for payloads larger than the maximum CAN payload of 8 bytes, by splitting the payload into multiple frames. The first response will have the data `10 14 49 02 01 35 4e 50`
- `0x10` indicates this is the first frame of a multi-frame response.
- `0x14` (20 in decimal) is the total number of bytes in the response.
- `0x49` is the response mode (`0x09` + `0x40`) (Response is always `0x40` + the Request Mode).
- `0x02` is the PID being responded to (0x02 for VIN).
- `0x01` is the number of data items (always 1 for VIN).
- `35 4E 50` are the first three characters of the VIN (`5NP`).

The scanner then sends a flow control message to the CAN ID `0x7E0` with the data `30 00 00 00 00 00 00 00` to indicate that it is ready to receive the rest of the VIN. The ECU will then send two more messages containing the rest of the VIN. Those messages will begin with the continuation bytes `21` and `22`, respectively, with the rest of the data being the VIN number.

These packets can all be found manually using a tool like Wireshark or through a script like the one included in `solve.py`.
![First Response Message](resp1.png)
![Flow Control Message](flow_control.png)
![Second Response Message](resp2.png)
![Third Response Message](resp3.png)

- https://en.wikipedia.org/wiki/ISO_15765-2
- https://en.wikipedia.org/wiki/OBD-II_PIDs#Service_09
- https://www.csselectronics.com/pages/obd2-explained-simple-intro

2. For this question, the odometer reading is not sent to the OBD-II scanner. Instead, it is sent to other modules by the Instrument Cluster at regular intervals. CAN packets that are not part of OBD-II are usually manufacturer-specific. This is why the dbc file was included. A DBC file is a text-based file format used in automotive communication systems to describe and decode CAN (Controller Area Network) bus data. The included `hyundai_cluster.dbc` file is a simplified dbc that contains a definition for only the instrument cluster. The relevant part of the DBC is
```
BO_ 1456 CLU12: 4 CLU
 SG_ CF_Clu_Odometer : 0|24@1+ (0.1,0.0) [0.0|1677721.4] "km"  _4WD,AAF,BCM,CUBIS,EMS,EPB,IBOX,LDWS_LKAS,SCC,TPMS
 ```
This defines a CAN message with the following attributes:
- `BO_` indicates the start of a message definition.
- `1456` is the CAN ID of the message.
- `CLU12` is the name of the message.
- `4` represents the Data Length Code (DLC), indicating the message contains 4 bytes of data.
- `CLU` is the transmitter of this message.

Within the message, a signal is defined:
- `SG_` indicates the start of a signal definition.
- `CF_Clu_Odometer` is the name of the signal.
- `0|24@1+` describes the signal's position and format:
    - Starts at bit 0
    - 24 bits long
    - `@1+` indicates Little Endian byte order and unsigned value
- `(0.1,0.0)` represents the scaling factor and offset:
    - Factor: 0.1
    - Offset: 0.0
- `[0.0|1677721.4]` shows the minimum and maximum values.
- `"km"` is the unit of measurement.
- The list at the end (_4WD,AAF,BCM,etc.) likely indicates which ECUs receive this signal.

Again, this can either be solved manually using the data from the DBC or by using a script. In Wireshark, we can see that the data bytes are `7f 93 0f 00`.
![Third Response Message](odometer.png)

Using the DBC, we know that this data is in Little Endian. Converting this to decimal, we get `1020799`. Using the DBC again, we know that the scaling factor is `0.1` and that the measurement is in `km`. This means that the car has `102079.9 km` or ~`63430 mi` (rounding up). This can also be scripted using the `cantools` Python library which can automatically decode CAN packets using a DBC, as shown in `solve2.py`.

- https://docs.openvehicles.com/en/latest/components/vehicle_dbc/docs/dbc-primer.html

### Answers
1. What is the VIN number of the car this CAN traffic was captured from?
    - `5NPD74LF8HH079095`
2. How many miles were on the car when this capture took place?  (Round to the nearest whole number in miles) 
    - `63430`

### Flag
`byuctf{5NPD74LF8HH079095_63430}`
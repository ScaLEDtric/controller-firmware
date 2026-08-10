# controller-firmware

The firmware for the onboard microcontrollers of the ScaLEDtric controllers.

## Features

- Reads the state of the controllers inputs (rotary encoder, buttons) and sends to the host application over serial USB using a custom binary protocol.
- Receives display information from the host application (e.g. LED display, sound effects, rumble) over the same serial USB connection.


// Note, added AI suggested code around serial comms
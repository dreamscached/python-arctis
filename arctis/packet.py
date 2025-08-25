"""
This module provides functionality to construct USB data packets specifically
for controlling the settings of an Arctis headset. It includes options for
configuring various features like sidetone levels, microphone settings,
equalizer settings, LED illumination, and more.
"""

# pylint: disable=invalid-name

from typing import Tuple
from io import BytesIO
import struct

class Packet: # pylint: disable=too-few-public-methods
    """
    Represents a USB data packet sent to an Arctis headset.

    :ivar _opcode: The operation code; the first two bytes of the packet.
    :vartype _opcode: int
    :ivar _bufsize: The size of the buffer, defaulting to 64 bytes.
    :vartype _bufsize: int
    :ivar _format: The format string for struct packing additional data.
    :vartype _format: str
    :ivar _values: The values to pack according to the given format.
    :vartype _values: tuple
    """

    def __init__(self, opcode, bufsize=64, format=None, values=None): # pylint: disable=redefined-builtin
        """
        Initializes a Packet instance.

        :param opcode: The operation code for the packet.
        :type opcode: int
        :param bufsize: The size of the buffer. Defaults to 64.
        :type bufsize: int, optional
        :param format: The struct format for packing data.
        :type format: str, optional
        :param values: The values to be packed using the format.
        :type values: tuple, optional
        """
        self._opcode = opcode
        self._bufsize = bufsize
        self._format = format
        self._values = values

    def getbytes(self) -> bytes:
        """
        Generates a byte array with the packet data.

        Packet buffer is initialized to all zeroes with packet data written starting
        from the 0th byte.

        :return: A byte array representing the packet data.
        :rtype: bytes
        """
        buffer = BytesIO(b"\x00" * self._bufsize)
        buffer.seek(0)

        opcode = struct.pack(">H", self._opcode)
        buffer.write(opcode)

        if self._format and self._values:
            data = struct.pack(self._format, *self._values)
            buffer.write(data)

        return buffer.getvalue()


def Commit() -> Packet:
    """
    Creates a Packet to commit and apply configuration changes to the headset.

    :return: A Packet configured to apply settings.
    :rtype: Packet
    """
    return Packet(opcode=0x06a3)

def SetSidetone(level: int) -> Packet:
    """
    Creates a Packet to set the sidetone level on the headset.

    :param level: The sidetone level, where 0 is off and 3 is maximum.
    :type level: int
    :return: A Packet to adjust the sidetone.
    :rtype: Packet
    """
    return Packet(opcode=0x0639, format="B", values=[level])

def SetMicMutedBrightness(level: int) -> Packet:
    """
    Creates a Packet to set the brightness of the muted mic LED indicator.

    :param level: The brightness level, where 0 is off and 3 is maximum.
    :type level: int
    :return: A Packet to adjust the LED brightness.
    :rtype: Packet
    """
    return Packet(opcode=0x06ae, format="B", values=[level])

def SetMicVolume(volume: int) -> Packet:
    """
    Creates a Packet to set the microphone input volume.

    :param volume: The volume level, where 1 is minimum and 10 is maximum.
    :type volume: int
    :return: A Packet to adjust the microphone volume.
    :rtype: Packet
    """
    return Packet(opcode=0x0637, format="B", values=[volume])

def SetEqualizer(freq: Tuple[int, int, int, int, int, int]) -> Packet:
    """
    Creates a Packet to set the equalizer frequency levels.

    :param freq: A tuple containing six frequency levels, each from 8 to 32.
    :type freq: Tuple[int, int, int, int, int, int]
    :return: A Packet to configure the equalizer.
    :rtype: Packet
    """
    return Packet(opcode=0x0633, format="BBBBBB", values=freq)

def SetIlluminationOff(side: int) -> Packet:
    """
    Creates a Packet to disable illumination on a specified side of the headset.

    :param side: The side to turn off, where 1 is left and 2 is right.
    :type side: int
    :return: A Packet to turn off illumination.
    :rtype: Packet
    """
    return Packet(opcode=0x06a5, format="B", values=[side])

def SetIlluminationSingleColor(side: int, color: Tuple[int, int, int]) -> Packet:
    """
    Creates a Packet to set single color illumination on a specified side of the headset.

    :param side: The side to illuminate, where 0 is left and 1 is right.
    :type side: int
    :param color: An RGB color tuple, each component ranging from 0 to 255.
    :type color: Tuple[int, int, int]
    :return: A Packet to set illumination in single color mode.
    :rtype: Packet
    """
    return Packet(
        opcode=0x06aa,
        bufsize=521,
        # Some padding bytes may actually have some value
        format="BxxxxxxxxxxBBxxxxxxBxBxxxxxBxxxxxxxBBBBBBBxBBBB",
        values=[
            side,
            0x00,   # unknown default 0x98
            0x00,   # unknown default 0x3a
            0x00,   # unknown default 0x55
            0x00,   # unknown default 0x96
            0x00,   # unknown default 0x01
            0x00,   # unknown default 0x02 (single color code flag?)
            *color,
            *color,
            *color,
            0x00    # unknown default 0xff
        ]
    )

def SetIlluminationBreathe(side: int, color: Tuple[int, int, int]) -> Packet:
    """
    Creates a Packet to set 'breathe' illumination on a specified side of the headset.

    :param side: The side to illuminate, where 0 is left and 1 is right.
    :type side: int
    :param color: An RGB color tuple, each component ranging from 0 to 255.
    :type color: Tuple[int, int, int]
    :return: A Packet to set illumination in breathe mode.
    :rtype: Packet
    """
    return Packet(
        opcode=0x06aa,
        bufsize=521,
        # Some padding bytes may actually have some value
        format="BxxxxxxxxxxBBxxxxxxBxBxxxxxBxxxxxxxBBBBBBBxxxxBBBBB",
        values=[
            side,
            0x30,   # unknown (fade in duration?) default 0x30
            0x75,   # unknown (stay duration?) default 0x75
            0x55,   # unknown default 0x55
            0x96,   # unknown default 0x96
            0x00,   # unknown default 0x00
            0x03,   # unknown default 0x03 (breathe color mode flag?)
            *color,
            *color,
            0x7f,   # unknown default 0x7f
            *color,
            0x7f    # unknown default 0x7f
        ]
    )

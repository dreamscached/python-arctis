# pylint: disable=invalid-name

from typing import Tuple
import platform

import usb

from .error import DeviceNotFoundError
from . import packet, const

class Arctis:
    def __init__(self, idVendor=const.USB_idVendor):
        self._device = Arctis._get_device(idVendor)
        self._platform = Arctis._get_platform(self._device)

    @staticmethod
    def _get_device(idVendor: int):
        if not (dev := usb.core.find(idVendor=idVendor)):
            raise DeviceNotFoundError("unable to locate Arctis headset USB device")
        return dev

    @staticmethod
    def _get_platform(dev):
        if platform.system() == "Linux":
            return _UsbBackendLinux(dev)
        raise NotImplementedError(f"no platform support for {platform.system()}")

    # Context manager magic

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()

    # Resource control

    def open(self):
        self._platform.acquire()

    def close(self):
        self._platform.release()

    # API calls

    def set_sidetone(self, level: int):
        self._platform.send(packet.SetSidetone(level))

    def set_muted_mic_brightness(self, level: int):
        self._platform.send(packet.SetMicMutedBrightness(level))

    def set_mic_volume(self, volume: int):
        self._platform.send(packet.SetMicVolume(volume))

    def set_equalizer(self, freq: Tuple[int, int, int, int, int, int]):
        self._platform.send(packet.SetEqualizer(freq))

    def set_illumination_off(self, side: int):
        self._platform.send(packet.SetIlluminationOff(side))

    def set_illumination_single_color(self, side: int, color: Tuple[int, int, int]):
        self._platform.send(packet.SetIlluminationSingleColor(side, color))

    def set_illumination_breathe(self, side: int, color: Tuple[int, int, int]):
        self._platform.send(packet.SetIlluminationBreathe(side, color))

    def commit(self):
        self._platform.send(packet.Commit())

class _UsbBackendLinux:
    """
    Handles USB operations for a device on Linux systems.

    This class is responsible for managing the device's USB interface state,
    including acquiring, releasing, and sending data to the device via control transfers.

    :param dev: The USB device to interact with.
    :type dev: USBDevice
    """

    def __init__(self, dev):
        """
        Initializes the _UsbBackendLinux instance with the given device.

        :param dev: The USB device to be managed by this backend.
        :type dev: USBDevice
        """

        self._device = dev

    def acquire(self):
        """
        Acquires control of the USB interface for the device.

        Detaches the kernel driver and claims the interface for control operations.
        """

        self._device.detach_kernel_driver(const.USB_ctrl_transfer_wIndex)
        usb.util.claim_interface(self._device, const.USB_ctrl_transfer_wIndex)

    def release(self):
        """
        Releases control of the USB interface for the device.

        Releases the interface and reattaches the kernel driver.
        """

        usb.util.release_interface(self._device, const.USB_ctrl_transfer_wIndex)
        self._device.attach_kernel_driver(const.USB_ctrl_transfer_wIndex)

    def send(self, data: packet.Packet | bytes):
        """
        Sends data to the USB device.

        If a Packet object is provided, it retrieves its bytes before sending.
        Performs a control transfer with the specified request parameters.

        :param data: The data to send, either as a Packet object or raw bytes.
        :type data: packet.Packet | bytes
        """

        if isinstance(data, packet.Packet):
            data = data.getbytes()
        self._device.ctrl_transfer(
            bmRequestType=const.USB_ctrl_transfer_bmRequestType,
            bRequest=const.USB_ctrl_transfer_bRequest,
            wValue=const.USB_ctrl_transfer_wValue,
            wIndex=const.USB_ctrl_transfer_wIndex,
            data_or_wLength=data
        )

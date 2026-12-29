# Prism startup artwork

![GRUB with a different selection](grub-1280x800-third.png)

Use the entire **system/grub** directory for normal displays or **system/compact** for 800 × 600. Keep the PF2 fonts and image files beside theme.txt. Both variants were exercised in a diskless virtual machine.

On Debian systems with a conventional GRUB setup, first back up the current theme and GRUB defaults. Copy the chosen directory to a new directory under /boot/grub/themes and point GRUB_THEME in the defaults to its absolute theme.txt path. Use your distribution’s GRUB configuration generator and syntax checker. To revert, restore the saved selection and regenerate the menu. Keep the prior theme until you have verified a physical boot. These assets do not change the boot order or install a bootloader.

The Python source in tools builds the menu artwork. The optional system/plymouth and system/sddm folders contain the separate Scarlet Afterglow themes. The lock directory contains the Plasma lock package. Use the matching theme selector for each desktop. To revert, select your previous package. For GNOME login artwork, see [the GNOME package](../GNOME/). Distributions differ in the files they include in the boot image. No installer here changes your initramfs.

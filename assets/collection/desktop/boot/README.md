# Boot branding artwork — staged only

These are **static design assets**, not an installed or tested boot theme.
Every profile includes a 1920×1080 splash composition and a transparent 256 px
emblem. The small progress line in the composition is a visual design sample;
it is not an actual boot progress indicator.

No GRUB configuration, initramfs, Plymouth scripts, GDM resources, Secure Boot
settings, or password-entry handlers are modified. Those paths depend on your
installed Zorin release, encryption setup, firmware, display scaling, and
existing boot theme. A follow-up installation on the actual device must keep
text/error visibility, escape-key fallback, and disk-encryption prompts intact,
and validate both boot and recovery before a boot theme can be called ready.

The ordinary desktop installer keeps these files only as artwork in the
user-local collection. It does not register or activate a boot theme.

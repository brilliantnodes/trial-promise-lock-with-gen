"""genlayer-test 0.29.2 direct mode: copy the warped clock into gl.message_raw (pattern reused from Attribution Desk v1)."""


def _patch_warp():
    from gltest.direct import vm as _vm

    original = _vm.VMContext._refresh_gl_message
    if getattr(original, "_patterns_patched", False):
        return

    def refresh(self):
        original(self)
        import sys as _sys

        gl = _sys.modules.get("genlayer.gl")
        if gl is not None and getattr(gl, "message_raw", None) is not None:
            gl.message_raw["datetime"] = self._datetime
            gl.message_raw["value"] = self._value

    refresh._patterns_patched = True
    _vm.VMContext._refresh_gl_message = refresh


_patch_warp()

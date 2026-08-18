class DemoOnlyProvider:
    """Deterministic local stand-in; it imports no SDK and performs no I/O."""
    mode = "demo"
    def confirm_demo(self, **_): return {"mode":"demo","confirmed":True,"fundsMoved":False}
    def confirm_signed_delivery_demo(self, **_): return {"mode":"demo","signedDelivery":True}
    def status(self, **_): return {"mode":"demo","available":False}
    def identify(self, **_): return {"mode":"demo","disabled":True}
    def estimate(self, **_): return {"mode":"demo","disabled":True}
    def search(self, **_): return {"mode":"demo","results":[]}
    def send(self, **_): return {"mode":"demo","sent":False}

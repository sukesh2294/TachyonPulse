
from profiler.engine.sampler import Sampler
from profiler.exporters.json_exporter import export_profile

class ProfilingController:

    def __init__(self, interval_ms=100):

        self.sampler = Sampler(
            interval_ms=interval_ms
        )

    def run(self, duration_seconds=5):

        print("TachyonPulse profiling started")

        samples = self.sampler.start(
            duration_seconds=duration_seconds
        )

        output = export_profile(samples)

        print("Profiling completed")
        print("Total samples:", len(samples))
        print("Output:", output)

        return samples

if __name__ == "__main__":

    controller = ProfilingController(
        interval_ms=100
    )

    controller.run(duration_seconds=5)
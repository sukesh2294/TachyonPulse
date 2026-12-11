
import cProfile
import pstats
from pstats import SortKey

def profile_application(target_function):

    profiler = cProfile.Profile()

    profiler.enable()

    target_function()

    profiler.disable()

    stats = pstats.Stats(profiler)

    stats.strip_dirs()
    stats.sort_stats(SortKey.CUMULATIVE)

    stats.print_stats(20)

    return stats
import warnings

# Ignore future/deprecation warnings
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)

# Ignore Google SDK version warning
warnings.filterwarnings(
    "ignore",
    message=".*google.api_core.*",
    category=FutureWarning
)

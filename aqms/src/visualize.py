import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def plot_series(times, raw, processed, path="signal.png"):
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(range(len(raw)), raw, label="raw (quantized)", alpha=0.6)
    ax.plot(range(len(processed)), processed, label="processed (EMA)")
    ax.set_xlabel("sample #")
    ax.set_ylabel("PM2.5, µg/m³")
    ax.set_title("AQMS: raw vs processed PM2.5")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path
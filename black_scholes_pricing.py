import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile


def data_Checking(txt):
    _, data = wavfile.read(txt, 'rb')
    data = data.astype(np.float64)

    std = np.std(data)
    mean = np.mean(data)
    data = (data - mean)/std

    return data


def Black_Scholes(S0, K, r, s, data, T):
    payoffs = []
    for i in range(len(data)):
        payoffs.append(max(S0 * np.exp((r - 1/2 * s**2) * T + s * np.sqrt(T) * data[i]) - K, 0)) 
    price = np.exp(-r * T) * np.mean(payoffs)

    st =  []
    time = int(252 * T)
    t = []
    dt = 1 / 252
    sample_idx = 0
    num_paths = min(100, len(data) // time)

    for i in range(time):
        t.append((i+1) * dt)
        st.append([])
        for j in range(num_paths):
            prev_price = S0 if i == 0 else st[i - 1][j]
            z = data[sample_idx]
            sample_idx += 1
            step_multiplier = np.exp((r - 0.5 * s**2) * dt + s * np.sqrt(dt) * z)
            st[i].append(prev_price * step_multiplier)
    
    plt.plot(t, st, lw=1, alpha=0.35)
    plt.title(f'Black-Scholes Monte Carlo Simulation ({num_paths} Paths)')
    plt.xlabel('Time $t$ (Years)')
    plt.ylabel('Stock Price $S_t$ (\\$)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

    print("Price of the call option is $", f"{price:.2f}", sep = "")

def main():
    infile = r"C:\Users\Vukasin Kosijer\Documents\Tongji_docs\analog_project\spice\noise_output.wav"
    data = data_Checking(infile)
    S0 = float(input("Input initial price $"))
    K = float(input("Input strike price in $"))
    r = float(input("Input fixed interest rate until the options expiration date "))
    T = float(input("Input options tenor in years "))
    s = float(input("Input the volatility "))
    Black_Scholes(S0, K, r, s, data, T)


main()
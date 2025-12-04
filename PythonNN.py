import numpy as np
import pandas as pd
import re
import os
import matplotlib.pyplot as plt
import control as ct

# ------------------------------
# Helper functions
# ------------------------------

def parse_resistor_value(value_str):
    """Convert '21k' -> 21000, '2m' -> 0.002, etc."""
    value_str = value_str.lower().replace(" ", "")
    if 'k' in value_str:
        return float(value_str.replace('k', '')) * 1000
    elif 'm' in value_str:
        return float(value_str.replace('m', '')) / 1000
    else:
        return float(value_str)

def resistor_to_weight(R):
    """
    Convert resistor value (ohms) to weight using empirical fit:
    w = 0.9365 - 0.0001017 * (0.8212 ** (-0.8908 * R + 0.6252))
    """
    R = R/1000
    return (0.9645 
            - 0.01389 * R 
            + 0.003806 * R**2 
            - 0.0004828 * R**3 
            + 3.038e-5 * R**4 
            - 1.001e-6 * R**5 
            + 1.648e-8 * R**6 
            - 1.073e-10 * R**7)
   # return 0.9365 - 0.0001017 * (0.8212 ** (-0.8908 * R/1000 + 0.6252))

def sigmoid(x):
    return (1.30662*2)*(1 / (1 + np.exp(-x))) - 1.30662

# def relu(x):
#     return np.minimum(np.maximum(0, x + 1.3)-1.3, 1.3)

def activation(x):
    return np.clip(x, -1.30662, 1.30662)


from scipy.signal import butter, filtfilt, lfilter



def analog_adder_chain(signal, fs):
    #setting up all componenet values
    #C1 = 4.7e-6
    C2 = 47e-6
    C3 = 0.1e-6
    R1 = 1000
    R2 = 100000
   

    #creating trasnfer function


    #H1 (modeling the 4.7 uF capacitor)
    signal = signal - np.mean(signal)

    #H2
    num2 = [1]
    denom2 = [R1*C2, 0]
    H2 = ct.tf(num2, denom2)

    #H3
    num3 = [C3, 0]
    denom3 = [C3, 1/R2]
    H3 = ct.tf(num3, denom3)

    #combining the transfer functions
    #H = ct.series(ct.series(H1, H2), H3)
    H = H2 * H3
    
    Ts = 1.0/fs
    Hz = ct.c2d(H, Ts, method='tustin')

    b = np.array(Hz.num[0][0])
    a = np.array(Hz.den[0][0])

    #filtered = lfilter(b,a,signal)
    filtered = lfilter(b,a,signal)
    return filtered



# ------------------------------
# User Paths (use Linux-style paths if running in WSL)
# ------------------------------

base_path = r"C:\Users\jackm\OneDrive\Documents\LTspice\ECGSPICE"
fname = os.path.join(base_path, "spice_pwm_data", "E00935_1.csv")
weights_file = os.path.join(base_path, "pot_values.txt")
voltages_file = os.path.join(base_path, "voltage_values.txt")

# ------------------------------
# Load input CSV data
# ------------------------------

num_inputs = 12
inputs = []
time = None

for i in range(1, num_inputs + 1):
    fname = os.path.join(base_path, "spice_pwm_data", f"E00935_{i}.csv")
    df = pd.read_csv(fname)
    if time is None:
        time = df.iloc[:, 0].to_numpy()
    y = df.iloc[:, 1].to_numpy()
    inputs.append(y)

inputs = np.stack(inputs, axis=1)
print("Input shape:", inputs.shape)

# ------------------------------
# Parse weights file
# ------------------------------

weights = {}
pattern = re.compile(r'\.param\s+(W\d+)\s*=\s*([\d\.]+k?)')

with open(weights_file, 'r') as f:
    for line in f:
        match = pattern.search(line.strip())
        if match:
            key, val = match.groups()
            R = parse_resistor_value(val)
            weights[key] = resistor_to_weight(R)

            # --- Debugging for W111 ---
            if key == "W111":
                print(f"\n--- Debug trace for {key} ---")
                print(f"Raw text: {val}")
                print(f"Parsed resistance: {R} ohms")
                print(f"Converted weight: {resistor_to_weight(R)}")
                print("-----------------------------")

print(f"Loaded {len(weights)} weights from file.")

# ------------------------------
# Parse voltage_values.txt to determine sign
# ------------------------------

voltages = {}
v_pattern = re.compile(r'\.param\s+(V\d+)\s*=\s*([\d\.]+)')

with open(voltages_file, 'r') as f:
    for line in f:
        match = v_pattern.search(line.strip())
        if match:
            key, val = match.groups()
            voltages[key] = float(val)

# Apply sign logic
for key in list(weights.keys()):
    # Find matching voltage key
    vkey = "V" + key[1:]  # Example: W111 -> V111
    if vkey in voltages and voltages[vkey] == 3.3:
        weights[key] *= -1

print(f"Applied voltage polarity to {len(voltages)} weight entries.")

# ------------------------------
# Determine network structure dynamically
# ------------------------------

layer_info = {}

for wname in weights.keys():
    match = re.match(r'W(\d)(\d)(\d+)', wname)
    if match:
        layer, neuron, input_idx = map(int, match.groups())
        if layer not in layer_info:
            layer_info[layer] = {'neurons': set(), 'inputs': set()}
        layer_info[layer]['neurons'].add(neuron)
        layer_info[layer]['inputs'].add(input_idx)

sorted_layers = sorted(layer_info.keys())
print("Detected layers:", sorted_layers)

for L in sorted_layers:
    layer_info[L]['neurons'] = sorted(layer_info[L]['neurons'])
    layer_info[L]['inputs'] = sorted(layer_info[L]['inputs'])
    n_neurons = len(layer_info[L]['neurons'])
    n_inputs = len(layer_info[L]['inputs'])
    print(f"Layer {L}: {n_inputs} inputs → {n_neurons} neurons")

# ------------------------------
# Forward propagation (old ltspice that had filter at every stage)
# ------------------------------

#  fs = 1 / (time[1] - time[0])  # actual sampling rate from CSV

#  layer_outputs = {0: inputs}

# for L in sorted_layers:
#     prev_out = layer_outputs[L - 1]
#     n_samples = prev_out.shape[0]
#     n_inputs = prev_out.shape[1]
#     n_neurons = len(layer_info[L]['neurons'])
#     outputs = np.zeros((n_samples, n_neurons))

#     for j in range(1, n_neurons + 1):
#         neuron_sum = np.zeros(n_samples)
#         for k in range(1, n_inputs + 1):
#             key = f"W{L}{j}{k}"
#             w = weights.get(key, 0)
#             neuron_sum += w * prev_out[:, k - 1] 

#         # linear propagation only
#         neuron_shaped = analog_adder_chain(neuron_sum, fs)

#         outputs[:, j - 1] = neuron_shaped  # no sigmoid anywhere

#     layer_outputs[L] = sigmoid(outputs)

# ------------------------------
# Forward propagation (newer ltspice that has filter only at last layer)

# ------------------------------
fs = 1 / (time[1] - time[0])  # actual sampling rate from CSV

layer_outputs = {0: inputs}

last_layer = sorted_layers[-1]

for L in sorted_layers:
    prev_out = layer_outputs[L - 1]
    n_samples = prev_out.shape[0]
    


    neuron_list = layer_info[L]['neurons']
    input_list = layer_info[L]['inputs']
    n_neurons = len(neuron_list)
    n_inputs = len(input_list)

    outputs = np.zeros((n_samples, n_neurons))
    for nj, neuron in enumerate(neuron_list):  # nj = 0-based index in array
        neuron_sum = np.zeros(n_samples)
        for ik, input_idx in enumerate(input_list):  # ik = 0-based index for prev_out
            key = f"W{L}{neuron}{input_idx}"
            w = weights.get(key, 0)
            neuron_sum += w * prev_out[:, ik]

        # Internal layers: linear sum only
        if L != last_layer:
            outputs[:, nj] = neuron_sum
        # Final layer: apply analog adder chain
        else:
            outputs[:, nj] = analog_adder_chain(neuron_sum, fs)

    # Apply sigmoid to hidden layers
    if L != last_layer:
        layer_outputs[L] = activation(outputs)
    else:
        layer_outputs[L] = outputs

# ------------------------------
# Diagnostics for first neuron
# ------------------------------
import matplotlib.pyplot as plt
import numpy as np

# --- config: which weight/neuron to inspect ---
# inspect_layer = sorted_layers[0]    # first layer number
# inspect_neuron = 1                  # neuron index (1-based)
# inspect_key_prefix = f"W{inspect_layer}{inspect_neuron}"

# print("\n--- DIAGNOSTICS FOR FIRST NEURON (layer {}, neuron {}) ---".format(inspect_layer, inspect_neuron))

# # 1) Print the weights that feed this neuron (all inputs)
# w_list = []
# for k in range(1, layer_info[inspect_layer]['inputs'].__len__() + 1):
#     key = f"W{inspect_layer}{inspect_neuron}{k}"
#     w = weights.get(key, None)
#     w_list.append((key, w))
# print("\nWeights feeding this neuron (key, value):")
# for key, w in w_list:
#     print(key, w)

# # 2) Count negative weights
# neg_count = sum(1 for (_,w) in w_list if w is not None and w < 0)
# print("\nNegative weights count:", neg_count, "of", len(w_list))

# # 3) Inspect sample of raw inputs used (first 100 samples) and their ranges
# prev_out = layer_outputs[inspect_layer - 1]   # inputs to this layer
# print("\nInputs to this layer shape:", prev_out.shape)
# mins = np.min(prev_out, axis=0)
# maxs = np.max(prev_out, axis=0)
# means = np.mean(prev_out, axis=0)
# print("per-input min, max, mean (first 12 inputs):")
# for i in range(min(12, prev_out.shape[1])):
#     print(f" input {i+1}: min={mins[i]:.6e}, max={maxs[i]:.6e}, mean={means[i]:.6e}")

# # 4) Compute the raw weighted sum (before activation) for this neuron
# neuron_sum = np.zeros(prev_out.shape[0])
# for k in range(1, prev_out.shape[1] + 1):
#     key = f"W{inspect_layer}{inspect_neuron}{k}"
#     w = weights.get(key, 0)
#     neuron_sum += w * prev_out[:, k-1]

# print("\nWeighted sum stats (before activation): min={:.6e}, max={:.6e}, mean={:.6e}, std={:.6e}"
#       .format(neuron_sum.min(), neuron_sum.max(), neuron_sum.mean(), neuron_sum.std()))

# # 5) Compare pre-activation vs post-activation (python output)
# post_act = layer_outputs[inspect_layer][:, inspect_neuron-1] if inspect_layer in layer_outputs else None
# if post_act is not None:
#     print("Post-activation stats: min={:.6e}, max={:.6e}, mean={:.6e}, std={:.6e}"
#           .format(post_act.min(), post_act.max(), post_act.mean(), post_act.std()))

# 6) Quick plots: neuron_sum, post-activation, and one representative input
# plt.figure(figsize=(10,6))
# plt.subplot(3,1,1)
# plt.plot(time, neuron_sum, label="neuron_sum (pre-act)")
# plt.legend()
# plt.subplot(3,1,2)
# if post_act is not None:
#     plt.plot(time, post_act, label="post_activation")
#     plt.legend()
# plt.subplot(3,1,3)
# plt.plot(time, prev_out[:,0], label="input 1 to layer")
# plt.plot(time, prev_out[:,1], label="input 2 to layer", alpha=0.6)
# plt.legend()
# plt.tight_layout()
# plt.show()


# ------------------------------
# Plot results
# ------------------------------

num_layers = len(sorted_layers)

# plt.figure(figsize=(12, 4))
# for i in range(inputs.shape[1]):
#     plt.plot(time, inputs[:, i], alpha=0.6, label=f"Input {i+1}")
# plt.title("Input Time Series (12 signals)")
# plt.xlabel("Time")
# plt.ylabel("Voltage")
# plt.legend()
# plt.tight_layout()
# plt.show()

# # Plot each hidden layer’s outputs

# for L in sorted_layers[:-1]:
#     plt.figure(figsize=(12, 4))
#     out = layer_outputs[L]
#     for j in range(out.shape[1]):
#         plt.plot(time, out[:, j], label=f"Neuron {j+1}")
#     plt.title(f"Layer {L} Outputs (After Sigmoid)")
#     plt.xlabel("Time")
#     plt.ylabel("Output Voltage (normalized)")
#     plt.legend()
#     plt.tight_layout()
#     plt.show()

# Plot final layer (2 neurons, linear)
final_out = layer_outputs[sorted_layers[-1]]
# ------------------------------
# Plot final layer outputs (2 neurons)
# ------------------------------

plt.figure(figsize=(12, 5))
plt.plot(time, final_out[:, 0], label="Output Neuron 1", color='blue')
if final_out.shape[1] > 1:
    plt.plot(time, final_out[:, 1], label="Output Neuron 2", color='red')
plt.title("Final Layer Outputs (Linear, No Sigmoid)")
plt.xlabel("Time")
plt.ylabel("Output Voltage")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()


print("Final output shape:", final_out.shape)
print("First few samples:\n", final_out[:10])

# This file should only have to be run once to create the .net
# This file creates the LTspice .net file for the full neural network source list.
# reference parameters (e.g., {V111}, {V112}, etc.) according to the known structure.

# ----- Configuration -----
output_net = "ltspice_full_source_netlist.net"

# Define neural network structure
structure = {
    1: (6, 12),  # layer 1: 12 neurons × 12 inputs
    2: (6, 6),    # layer 2: 6 × 6
    3: (6, 6),    # layer 3: 6 × 6
    4: (6, 6),    # layer 4: 6 × 6
    5: (2, 6),    # layer 5: 2 × 6
}

# ----- Generate .net file -----
with open(output_net, "w") as f:
    f.write("* Auto-generated LTspice netlist\n")
    f.write("* Voltage sources reference parameters (e.g., {V111})\n\n")

    index = 1  # voltage source counter

    for layer, (neurons, inputs) in structure.items():
        f.write(f"* ----- Layer {layer} -----\n")
        for neuron in range(1, neurons + 1):
            for setter in range(1, inputs + 1):
                node = f"S{layer}{neuron}{setter}"
                param = f"V{layer}{neuron}{setter}"
                f.write(f"V{index+12} {node} 0 {{{param}}}\n")
                index += 1
        f.write("\n")

    f.write(".include voltage_values.txt\n.backanno\n.end\n")

print(f"Generated {output_net} with {index - 1} voltage sources.")

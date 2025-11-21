#This file creates two text files for LTspice to set parameter values to
#the pot_values.txt is the output list of resistance values like below
#.param W111 = 1k
#.param W112 = 2k

#voltage_values.txt is the output list of voltages to set the weights to negative(3.3V)/positive(0V) like below
#.param V111 = 0
#.param V112 = 3.3

import random

def generate_parameters():
    pot_lines = []
    volt_lines = []

    structure = {
        1: (6, 12),  # layer: (neurons, connections)
        2: (6, 6),
        3: (6, 6),
        4: (6, 6),
        5: (2, 6),
    }

    pot_lines.append("* Potentiometer Values")
    volt_lines.append("* Input Voltage Values")

    for layer, (neurons, conns) in structure.items():
        pot_lines.append(f"\n* ----- Layer {layer} -----")
        volt_lines.append(f"\n* ----- Layer {layer} -----")

        for neuron in range(1, neurons + 1):
            for conn in range(1, conns + 1):
                tag = f"{layer}{neuron}{conn}"

                # Random weight between -49k and +49k
                value = random.randint(-49, 49)

                # Potentiometer file uses magnitude (absolute value)
                pot_lines.append(f".param W{tag} = {abs(value)}k")

                # Voltage file depends on sign (negative → 3.3V, positive → 0V)
                voltage = 3.3 if value < 0 else 0
                volt_lines.append(f".param V{tag} = {voltage}")

    return pot_lines, volt_lines


if __name__ == "__main__":
    pot_lines, volt_lines = generate_parameters()

    with open("pot_values.txt", "w") as f:
        f.write("\n".join(pot_lines))
    print("Generated 'pot_values.txt'")

    with open("voltage_values.txt", "w") as f:
        f.write("\n".join(volt_lines))
    print("Generated 'voltage_values.txt'")

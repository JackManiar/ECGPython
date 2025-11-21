#this created random weights for the potentiometers to be set to
import random

def generate_pot_values():
    lines = []

    # ----- LAYER 1: 6 neurons, 12 connections -----
    lines.append("* ----- Layer 1 -----")
    for neuron in range(1, 7):
        for conn in range(1, 13):
            tag = f"W1{neuron}{conn}"
            value = random.randint(1, 49)  # kΩ
            lines.append(f".param {tag} = {value}k")

    # ----- LAYERS 2–4: 6 neurons, 6 connections -----
    for layer in range(2, 5):
        lines.append(f"\n* ----- Layer {layer} -----")
        for neuron in range(1, 7):
            for conn in range(1, 7):
                tag = f"W{layer}{neuron}{conn}"
                value = random.randint(1, 49)
                lines.append(f".param {tag} = {value}k")

    # ----- LAYER 5: 2 neurons, 6 connections -----
    lines.append("\n* ----- Layer 5 -----")
    for neuron in range(1, 3):
        for conn in range(1, 7):
            tag = f"W5{neuron}{conn}"
            value = random.randint(1, 49)
            lines.append(f".param {tag} = {value}k")

    return lines


if __name__ == "__main__":
    lines = generate_pot_values()
    with open("pot_values.txt", "w") as f:
        f.write("\n".join(lines))
    print(f"Generated {len(lines)} parameter definitions in 'pot_values.txt'")

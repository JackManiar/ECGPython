# This file should only have to be run once to create the .net file
#  This code created the layers of potentiometers with proper output nets for use on the AnalogFNN ltspice schematic
# ltspice_net_generator_full.py
# Generates LTspice potentiometer instances and appends block definitions.

def generate_pot_lines():
    lines = []
    count = 1

    # ----- LAYER 1 -----
    lines.append("* ----- Layer 1: 6 neurons, 12 connections each -----")
    for neuron in range(1, 7):
        for conn in range(1, 13):
            tag = f"W1{neuron}{conn}"
            lines.append(f"X§X{count} {tag} potentiometer params: R1val = {{{tag}}}")
            count += 1

    # ----- LAYER 2 -----
    lines.append("\n* ----- Layer 2: 6 neurons, 6 connections each -----")
    for neuron in range(1, 7):
        for conn in range(1, 7):
            tag = f"W2{neuron}{conn}"
            lines.append(f"X§X{count} {tag} potentiometer params: R1val = {{{tag}}}")
            count += 1

    # ----- LAYER 3 -----
    lines.append("\n* ----- Layer 3: 6 neurons, 6 connections each -----")
    for neuron in range(1, 7):
        for conn in range(1, 7):
            tag = f"W3{neuron}{conn}"
            lines.append(f"X§X{count} {tag} potentiometer params: R1val = {{{tag}}}")
            count += 1

    # ----- LAYER 4 -----
    lines.append("\n* ----- Layer 4: 6 neurons, 6 connections each -----")
    for neuron in range(1, 7):
        for conn in range(1, 7):
            tag = f"W4{neuron}{conn}"
            lines.append(f"X§X{count} {tag} potentiometer params: R1val = {{{tag}}}")
            count += 1

    # ----- LAYER 5 -----
    lines.append("\n* ----- Layer 5: 2 neurons, 6 connections each -----")
    for neuron in range(1, 3):
        for conn in range(1, 7):
            tag = f"W5{neuron}{conn}"
            lines.append(f"X§X{count} {tag} potentiometer params: R1val = {{{tag}}}")
            count += 1

    return lines


def generate_footer():
    footer = """
* ----- Block symbol definitions -----
.subckt potentiometer W_OUT
V1 N002 0 5
R1 N001 W_OUT {R1val}
R2 W_OUT 0 {50k - {R1val}}
R3 N001 N002 1k
.param R1val=10k
.ends potentiometer


.include pot_values.txt
.backanno
.end
"""
    return footer.strip("\n")


if __name__ == "__main__":
    lines = generate_pot_lines()
    footer = generate_footer()
    output_file = "ltspice_full_pot_netlist.net"

    with open(output_file, "w") as f:
        f.write("\n".join(lines))
        f.write("\n\n" + footer + "\n")

    print(f"Generated {len(lines)} potentiometer lines into '{output_file}'")

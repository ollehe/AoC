#include <iostream>
#include <string> 
#include <vector>
#include <fstream>
#include <map>

std::map<char, std::string> hex_to_binary = {
    {'0', "0000"},
    {'1', "0001"},
    {'2', "0010"},
    {'3', "0011"},
    {'4', "0100"},
    {'5', "0101"},
    {'6', "0110"},
    {'7', "0111"},
    {'8', "1000"},
    {'9', "1001"},
    {'A', "1010"},
    {'B', "1011"},
    {'C', "1100"},
    {'D', "1101"},
    {'E', "1110"},
    {'F', "1111"}
};

std::vector<std::string> readFile(std::string str) {
	std::vector< std::string > input;
	std::ifstream inputFile(str);
	if (!inputFile.is_open()) {
		// Handle the error if the file couldn't be opened
		std::cerr << "Error opening the file." << std::endl;
		return input;
	}
	std::string line;
	while (std::getline(inputFile, line)) {
		if (line != "") {
			// Process the line here
			input.push_back(line);
		}
	}
	inputFile.close();
	return input;
}

std::string convertToBitString( std::string hexa_string) {
	std::string bit_string; 
	for (const char& hexa_char : hexa_string) {
		bit_string += hex_to_binary[hexa_char];
	}
	return bit_string;
}
int convertBinaryStringToInt(const std::string& bit_string) {
	int converted_value = 0;
	for (char bit : bit_string) {
		converted_value = converted_value * 2 + (bit - '0');
	}
	return converted_value;
}

// Returns {version sum, position after the packet}
std::pair<int, int> computePacket(const std::string& bit_string, int position) {
	int version_sum = convertBinaryStringToInt(bit_string.substr(position, 3));
	int type_id = convertBinaryStringToInt(bit_string.substr(position + 3, 3));
	position += 6;

	if (type_id == 4) {
		// Skip groups up to and including the one starting with 0
		while (bit_string[position] == '1') {
			position += 5;
		}
		return {version_sum, position + 5};
	}

	char length_type = bit_string[position];
	position += 1;
	if (length_type == '0') {
		int total_length = convertBinaryStringToInt(bit_string.substr(position, 15));
		position += 15;
		int end = position + total_length;
		while (position < end) {
			auto [sub_sum, next] = computePacket(bit_string, position);
			version_sum += sub_sum;
			position = next;
		}
	}
	else {
		int packet_count = convertBinaryStringToInt(bit_string.substr(position, 11));
		position += 11;
		for (int i = 0; i < packet_count; i++) {
			auto [sub_sum, next] = computePacket(bit_string, position);
			version_sum += sub_sum;
			position = next;
		}
	}
	return {version_sum, position};
}

int main()
{
	std::vector<std::string> data = readFile("input.txt");
	if (data.empty()) {
		return 1;
	}
	std::string bit_string = convertToBitString(data[0]);
	std::cout << computePacket(bit_string, 0).first << std::endl;
}

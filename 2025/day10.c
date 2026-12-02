#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include "hash.h"

static const uint64_t MAX_LINES = 4096;
static const uint64_t MAX_LINE_LENGTH = 4096;
#define MAX_LIGHTS 32
#define MAX_BUTTONS 32
#define MAX_SEARCH_LIGHTS 24 // BFS stores 2^lights states

// Indices of the lights a button toggles
typedef struct {
	uint64_t lights[MAX_LIGHTS];
	uint64_t numberOfLights;
} Button;

typedef struct {
	bool targetLights[MAX_LIGHTS]; // true means on
	uint64_t numberOfLights;
	Button buttons[MAX_BUTTONS];
	uint64_t numberOfButtons;
	uint64_t joltages[MAX_LIGHTS];
	uint64_t numberOfJoltages;
} Machine;

static uint64_t readFile(const char *fileName, char **lines)
{
	FILE *file = fopen(fileName, "r");
	if (file == NULL) {
		perror("Error opening file");
		exit(EXIT_FAILURE);
	}
	char buffer[MAX_LINE_LENGTH];
	uint64_t count = 0;
	while (fgets(buffer, sizeof(buffer), file) != NULL &&
	       count < MAX_LINES) {
		lines[count] = malloc(strlen(buffer) +
				      1); // Allocate memory for each line
		if (lines[count] == NULL) {
			perror("Error allocating memory");
			fclose(file);
			exit(EXIT_FAILURE);
		}

		strcpy(lines[count], buffer); // Copy the line into the array

		uint64_t len = strlen(lines[count]);
		if (len > 0 && lines[count][len - 1] == '\n') {
			lines[count][len - 1] =
				'\0'; // Replace newline with null terminator
		}
		count++;
	}
	fclose(file);
	return count; // Return the number of lines read
}

static void parseError(const char *message, const char *line)
{
	fprintf(stderr, "Error parsing input: %s: %s\n", message, line);
	exit(EXIT_FAILURE);
}

// Parse "a,b,c" up to the closing character; cursor starts after the opener
static uint64_t parseNumberList(const char **cursor, char closing,
				uint64_t *values, uint64_t maxValues,
				const char *line)
{
	uint64_t count = 0;
	while (**cursor != closing) {
		if (count == maxValues) {
			parseError("too many values", line);
		}
		char *end;
		values[count++] = strtoull(*cursor, &end, 10);
		if (end == *cursor) {
			parseError("expected number", line);
		}
		*cursor = end;
		if (**cursor == ',') {
			(*cursor)++;
		} else if (**cursor != closing) {
			parseError("expected ',' or closing bracket", line);
		}
	}
	(*cursor)++; // Skip the closing character
	return count;
}

static void parseMachine(const char *line, Machine *machine)
{
	const char *cursor = line;
	memset(machine, 0, sizeof(*machine));

	// Indicator light diagram: [.##.]
	if (*cursor != '[') {
		parseError("expected '['", line);
	}
	cursor++;
	while (*cursor == '.' || *cursor == '#') {
		if (machine->numberOfLights == MAX_LIGHTS) {
			parseError("too many lights", line);
		}
		machine->targetLights[machine->numberOfLights++] = *cursor ==
								   '#';
		cursor++;
	}
	if (*cursor != ']') {
		parseError("expected ']'", line);
	}
	cursor++;

	// Buttons (a,b,...) followed by joltages {a,b,...}
	while (*cursor != '\0') {
		if (*cursor == ' ') {
			cursor++;
		} else if (*cursor == '(') {
			if (machine->numberOfButtons == MAX_BUTTONS) {
				parseError("too many buttons", line);
			}
			cursor++;
			Button *button =
				&machine->buttons[machine->numberOfButtons++];
			button->numberOfLights = parseNumberList(
				&cursor, ')', button->lights, MAX_LIGHTS, line);
			for (uint64_t i = 0; i < button->numberOfLights; i++) {
				if (button->lights[i] >=
				    machine->numberOfLights) {
					parseError("light index out of range",
						   line);
				}
			}
		} else if (*cursor == '{') {
			cursor++;
			machine->numberOfJoltages =
				parseNumberList(&cursor, '}', machine->joltages,
						MAX_LIGHTS, line);
		} else {
			parseError("unexpected character", line);
		}
	}
}

static void parseInput(char **data, uint64_t rows, Machine **machines)
{
	*machines = malloc(rows * sizeof(Machine));
	if (*machines == NULL) {
		perror("Error allocating memory");
		exit(EXIT_FAILURE);
	}
	for (uint64_t row = 0; row < rows; row++) {
		parseMachine(data[row], &(*machines)[row]);
	}
}

// Light states as bitmasks: bit i is light i
static uint64_t targetMask(const Machine *machine)
{
	uint64_t mask = 0;
	for (uint64_t i = 0; i < machine->numberOfLights; i++) {
		if (machine->targetLights[i]) {
			mask |= 1ULL << i;
		}
	}
	return mask;
}

static uint64_t buttonMask(const Button *button)
{
	uint64_t mask = 0;
	for (uint64_t i = 0; i < button->numberOfLights; i++) {
		mask |= 1ULL << button->lights[i];
	}
	return mask;
}

// BFS from all lights off to the target; each button press XORs its mask
static uint64_t fewestPresses(const Machine *machine)
{
	if (machine->numberOfLights > MAX_SEARCH_LIGHTS) {
		fprintf(stderr, "Too many lights for BFS: %lu\n",
			machine->numberOfLights);
		exit(EXIT_FAILURE);
	}
	uint64_t numberOfStates = 1ULL << machine->numberOfLights;
	uint64_t *distances = malloc(numberOfStates * sizeof(uint64_t));
	uint64_t *queue = malloc(numberOfStates * sizeof(uint64_t));
	if (distances == NULL || queue == NULL) {
		perror("Error allocating memory");
		exit(EXIT_FAILURE);
	}
	for (uint64_t state = 0; state < numberOfStates; state++) {
		distances[state] = UINT64_MAX; // Unvisited
	}

	uint64_t buttonMasks[MAX_BUTTONS];
	for (uint64_t i = 0; i < machine->numberOfButtons; i++) {
		buttonMasks[i] = buttonMask(&machine->buttons[i]);
	}
	uint64_t target = targetMask(machine);

	uint64_t head = 0;
	uint64_t tail = 0;
	distances[0] = 0;
	queue[tail++] = 0;
	while (head < tail) {
		uint64_t state = queue[head++];
		if (state == target) {
			break;
		}
		for (uint64_t i = 0; i < machine->numberOfButtons; i++) {
			uint64_t next = state ^ buttonMasks[i];
			if (distances[next] == UINT64_MAX) {
				distances[next] = distances[state] + 1;
				queue[tail++] = next;
			}
		}
	}

	uint64_t presses = distances[target];
	free(distances);
	free(queue);
	if (presses == UINT64_MAX) {
		fprintf(stderr, "Target is unreachable\n");
		exit(EXIT_FAILURE);
	}
	return presses;
}

#define MAX_COUNTERS 12 // Memo key packs counters into two uint64_t
#define COUNTER_BITS 10 // Bits per counter in the memo key
#define COUNTERS_PER_WORD 6
#define MAX_SUBSET_BUTTONS 16 // Subsets are precomputed: 2^buttons of them

// Every subset of buttons pressed once, precomputed for part 2
typedef struct {
	const Machine *machine;
	uint64_t numberOfSubsets;
	uint64_t *parities; // Parity pattern of the counters, bit j is counter j
	uint64_t *presses; // Number of buttons in the subset
	uint64_t *effects; // Amount added to each counter, numberOfJoltages each
	HashTable memo; // Packed targets -> fewest presses
} JoltageSolver;

static void initializeJoltageSolver(JoltageSolver *solver,
				    const Machine *machine)
{
	if (machine->numberOfJoltages > MAX_COUNTERS ||
	    machine->numberOfButtons > MAX_SUBSET_BUTTONS) {
		fprintf(stderr, "Machine too large for joltage solver\n");
		exit(EXIT_FAILURE);
	}
	for (uint64_t j = 0; j < machine->numberOfJoltages; j++) {
		if (machine->joltages[j] >= (1ULL << COUNTER_BITS)) {
			fprintf(stderr, "Joltage too large for memo key\n");
			exit(EXIT_FAILURE);
		}
	}
	uint64_t numberOfCounters = machine->numberOfJoltages;
	solver->machine = machine;
	solver->numberOfSubsets = 1ULL << machine->numberOfButtons;
	solver->parities = calloc(solver->numberOfSubsets, sizeof(uint64_t));
	solver->presses = calloc(solver->numberOfSubsets, sizeof(uint64_t));
	solver->effects = calloc(solver->numberOfSubsets * numberOfCounters,
				 sizeof(uint64_t));
	if (solver->parities == NULL || solver->presses == NULL ||
	    solver->effects == NULL) {
		perror("Error allocating memory");
		exit(EXIT_FAILURE);
	}
	for (uint64_t subset = 0; subset < solver->numberOfSubsets; subset++) {
		uint64_t *effect = &solver->effects[subset * numberOfCounters];
		for (uint64_t i = 0; i < machine->numberOfButtons; i++) {
			if (!(subset & (1ULL << i))) {
				continue;
			}
			solver->presses[subset]++;
			const Button *button = &machine->buttons[i];
			for (uint64_t k = 0; k < button->numberOfLights; k++) {
				effect[button->lights[k]]++;
			}
		}
		for (uint64_t j = 0; j < numberOfCounters; j++) {
			if (effect[j] % 2 == 1) {
				solver->parities[subset] |= 1ULL << j;
			}
		}
	}
	initializeHashTable(&solver->memo, 1ULL << 16);
}

static void freeJoltageSolver(JoltageSolver *solver)
{
	free(solver->parities);
	free(solver->presses);
	free(solver->effects);
	freeHashTable(&solver->memo);
}

static Key packTargets(const uint64_t *targets, uint64_t numberOfCounters)
{
	Key key = { .a = 0, .b = 0 };
	for (uint64_t j = 0; j < numberOfCounters; j++) {
		uint64_t shift = (j % COUNTERS_PER_WORD) * COUNTER_BITS;
		if (j < COUNTERS_PER_WORD) {
			key.a |= targets[j] << shift;
		} else {
			key.b |= targets[j] << shift;
		}
	}
	return key;
}

// Press a parity-matching subset once, then solve half of what remains
static uint64_t solveJoltages(JoltageSolver *solver, const uint64_t *targets)
{
	uint64_t numberOfCounters = solver->machine->numberOfJoltages;
	bool allZero = true;
	uint64_t parity = 0;
	for (uint64_t j = 0; j < numberOfCounters; j++) {
		if (targets[j] != 0) {
			allZero = false;
		}
		if (targets[j] % 2 == 1) {
			parity |= 1ULL << j;
		}
	}
	if (allZero) {
		return 0;
	}
	Key key = packTargets(targets, numberOfCounters);
	uint64_t cached;
	if (lookUpKey(&solver->memo, key, &cached)) {
		return cached;
	}

	uint64_t best = UINT64_MAX; // Unreachable
	for (uint64_t subset = 0; subset < solver->numberOfSubsets; subset++) {
		if (solver->parities[subset] != parity) {
			continue;
		}
		const uint64_t *effect =
			&solver->effects[subset * numberOfCounters];
		uint64_t halved[MAX_COUNTERS];
		bool valid = true;
		for (uint64_t j = 0; j < numberOfCounters; j++) {
			if (effect[j] > targets[j]) {
				valid = false;
				break;
			}
			halved[j] = (targets[j] - effect[j]) / 2;
		}
		if (!valid) {
			continue;
		}
		uint64_t halvedPresses = solveJoltages(solver, halved);
		if (halvedPresses == UINT64_MAX) {
			continue;
		}
		uint64_t total = solver->presses[subset] + 2 * halvedPresses;
		if (total < best) {
			best = total;
		}
	}
	insertKey(&solver->memo, key, best);
	return best;
}

static uint64_t fewestJoltagePresses(const Machine *machine)
{
	JoltageSolver solver;
	initializeJoltageSolver(&solver, machine);
	uint64_t presses = solveJoltages(&solver, machine->joltages);
	freeJoltageSolver(&solver);
	if (presses == UINT64_MAX) {
		fprintf(stderr, "Joltage target is unreachable\n");
		exit(EXIT_FAILURE);
	}
	return presses;
}

int main(void)
{
	char *data[MAX_LINES];
	// Read file
	uint64_t rows = readFile("input.txt", data);
	// Parse data
	Machine *machines;
	parseInput(data, rows, &machines);
	// Free memory
	for (uint64_t i = 0; i < rows; i++) {
		free(data[i]);
	}
	uint64_t totalPresses = 0;
	for (uint64_t i = 0; i < rows; i++) {
		totalPresses += fewestPresses(&machines[i]);
	}
	printf("Part 1: %lu\n", totalPresses);
	uint64_t totalJoltagePresses = 0;
	for (uint64_t i = 0; i < rows; i++) {
		totalJoltagePresses += fewestJoltagePresses(&machines[i]);
	}
	printf("Part 2: %lu\n", totalJoltagePresses);
	// Free memory
	free(machines);
	return 0;
}

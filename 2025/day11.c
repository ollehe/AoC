#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

static const uint64_t MAX_LINES = 4096;
static const uint64_t MAX_LINE_LENGTH = 4096;
#define NAME_LENGTH 3
#define MAX_DEVICES (26 * 26 * 26) // Every three-letter lowercase name

typedef struct {
	char name[NAME_LENGTH + 1];
	uint64_t *outputs; // Indices of the devices this one feeds into
	uint64_t numberOfOutputs;
} Device;

typedef struct {
	Device *devices;
	uint64_t numberOfDevices;
	int64_t indexOfName[MAX_DEVICES]; // Name code -> device index, -1 if none
} Graph;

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

// Map a three-letter lowercase name to 0 .. MAX_DEVICES - 1
static uint64_t nameCode(const char *name, const char *line)
{
	uint64_t code = 0;
	for (uint64_t i = 0; i < NAME_LENGTH; i++) {
		if (name[i] < 'a' || name[i] > 'z') {
			parseError("expected three lowercase letters", line);
		}
		code = code * 26 + (uint64_t)(name[i] - 'a');
	}
	return code;
}

static uint64_t findOrAddDevice(Graph *graph, const char *name,
				const char *line)
{
	uint64_t code = nameCode(name, line);
	if (graph->indexOfName[code] >= 0) {
		return (uint64_t)graph->indexOfName[code];
	}
	uint64_t index = graph->numberOfDevices++;
	Device *device = &graph->devices[index];
	memcpy(device->name, name, NAME_LENGTH);
	device->name[NAME_LENGTH] = '\0';
	device->outputs = NULL;
	device->numberOfOutputs = 0;
	graph->indexOfName[code] = (int64_t)index;
	return index;
}

// Parse "abc: def ghi" into device abc with outputs def and ghi
static void parseDevice(Graph *graph, const char *line)
{
	if (strlen(line) < NAME_LENGTH + 1 || line[NAME_LENGTH] != ':') {
		parseError("expected 'abc:'", line);
	}
	uint64_t index = findOrAddDevice(graph, line, line);
	if (graph->devices[index].outputs != NULL) {
		parseError("device listed twice", line);
	}

	// Each output is " abc", so the count follows from the length
	const char *cursor = line + NAME_LENGTH + 1;
	uint64_t length = strlen(cursor);
	if (length % (NAME_LENGTH + 1) != 0) {
		parseError("malformed output list", line);
	}
	uint64_t numberOfOutputs = length / (NAME_LENGTH + 1);
	uint64_t *outputs = malloc((numberOfOutputs + 1) * sizeof(uint64_t));
	if (outputs == NULL) {
		perror("Error allocating memory");
		exit(EXIT_FAILURE);
	}
	for (uint64_t i = 0; i < numberOfOutputs; i++) {
		if (*cursor != ' ') {
			parseError("expected ' '", line);
		}
		cursor++;
		// May add new devices, so look the device up by index afterwards
		outputs[i] = findOrAddDevice(graph, cursor, line);
		cursor += NAME_LENGTH;
	}
	graph->devices[index].outputs = outputs;
	graph->devices[index].numberOfOutputs = numberOfOutputs;
}

static Graph *parseInput(char **data, uint64_t rows)
{
	Graph *graph = malloc(sizeof(Graph));
	if (graph == NULL) {
		perror("Error allocating memory");
		exit(EXIT_FAILURE);
	}
	graph->devices = malloc(MAX_DEVICES * sizeof(Device));
	if (graph->devices == NULL) {
		perror("Error allocating memory");
		exit(EXIT_FAILURE);
	}
	graph->numberOfDevices = 0;
	for (uint64_t i = 0; i < MAX_DEVICES; i++) {
		graph->indexOfName[i] = -1;
	}
	for (uint64_t row = 0; row < rows; row++) {
		parseDevice(graph, data[row]);
	}
	return graph;
}

static void freeGraph(Graph *graph)
{
	for (uint64_t i = 0; i < graph->numberOfDevices; i++) {
		free(graph->devices[i].outputs);
	}
	free(graph->devices);
	free(graph);
}

static uint64_t findDevice(const Graph *graph, const char *name)
{
	int64_t index = graph->indexOfName[nameCode(name, name)];
	if (index < 0) {
		fprintf(stderr, "Device %s not found\n", name);
		exit(EXIT_FAILURE);
	}
	return (uint64_t)index;
}

// Memoized DFS: paths from a device is the sum over its outputs
static uint64_t countPathsFrom(const Graph *graph, uint64_t from, uint64_t to,
			       const bool *blocked, uint64_t *memo,
			       bool *visiting)
{
	if (blocked[from]) {
		return 0;
	}
	if (from == to) {
		return 1;
	}
	if (memo[from] != UINT64_MAX) {
		return memo[from];
	}
	if (visiting[from]) {
		fprintf(stderr, "Cycle through device %s\n",
			graph->devices[from].name);
		exit(EXIT_FAILURE);
	}
	visiting[from] = true;
	uint64_t paths = 0;
	const Device *device = &graph->devices[from];
	for (uint64_t i = 0; i < device->numberOfOutputs; i++) {
		paths += countPathsFrom(graph, device->outputs[i], to, blocked,
					memo, visiting);
	}
	visiting[from] = false;
	memo[from] = paths;
	return paths;
}

// Paths from fromName to toName that avoid every device in avoidedNames
static uint64_t countPaths(const Graph *graph, const char *fromName,
			   const char *toName, const char **avoidedNames,
			   uint64_t numberOfAvoided)
{
	uint64_t from = findDevice(graph, fromName);
	uint64_t to = findDevice(graph, toName);
	uint64_t *memo = malloc(graph->numberOfDevices * sizeof(uint64_t));
	bool *visiting = calloc(graph->numberOfDevices, sizeof(bool));
	bool *blocked = calloc(graph->numberOfDevices, sizeof(bool));
	if (memo == NULL || visiting == NULL || blocked == NULL) {
		perror("Error allocating memory");
		exit(EXIT_FAILURE);
	}
	for (uint64_t i = 0; i < graph->numberOfDevices; i++) {
		memo[i] = UINT64_MAX; // Not computed yet
	}
	for (uint64_t i = 0; i < numberOfAvoided; i++) {
		blocked[findDevice(graph, avoidedNames[i])] = true;
	}
	uint64_t paths =
		countPathsFrom(graph, from, to, blocked, memo, visiting);
	free(memo);
	free(visiting);
	free(blocked);
	return paths;
}

// Inclusion-exclusion: all paths minus those missing dac or fft
static uint64_t countPathsThroughDacAndFft(const Graph *graph)
{
	const char *noDac[] = { "dac" };
	const char *noFft[] = { "fft" };
	const char *neither[] = { "dac", "fft" };
	uint64_t all = countPaths(graph, "svr", "out", NULL, 0);
	uint64_t withoutDac = countPaths(graph, "svr", "out", noDac, 1);
	uint64_t withoutFft = countPaths(graph, "svr", "out", noFft, 1);
	uint64_t withoutEither = countPaths(graph, "svr", "out", neither, 2);
	// Add before subtracting so the unsigned result never goes negative
	return all + withoutEither - withoutDac - withoutFft;
}

int main(void)
{
	char *data[MAX_LINES];
	// Read file
	uint64_t rows = readFile("input.txt", data);
	// Parse data
	Graph *graph = parseInput(data, rows);
	// Free memory
	for (uint64_t i = 0; i < rows; i++) {
		free(data[i]);
	}
	printf("Part 1: %lu\n", countPaths(graph, "you", "out", NULL, 0));
	printf("Part 2: %lu\n", countPathsThroughDacAndFft(graph));
	// Free memory
	freeGraph(graph);
	return 0;
}

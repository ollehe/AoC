#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

static const uint64_t MAX_LINES = 4096;
static const uint64_t MAX_LINE_LENGTH = 4096;
#define MAX_SHAPES 16
#define MAX_SHAPE_SIZE 8

// A present shape; cells[row][col] is true for '#'
typedef struct {
	uint64_t width;
	uint64_t height;
	bool cells[MAX_SHAPE_SIZE][MAX_SHAPE_SIZE];
} Shape;

// A region under a tree and how many presents of each shape it must hold
typedef struct {
	uint64_t width;
	uint64_t height;
	uint64_t counts[MAX_SHAPES];
} Region;

typedef struct {
	Shape shapes[MAX_SHAPES];
	uint64_t numberOfShapes;
	Region *regions;
	uint64_t numberOfRegions;
} Puzzle;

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

// Parse an unsigned number and advance the cursor past it
static uint64_t parseNumber(const char **cursor, const char *line)
{
	char *end;
	uint64_t value = strtoull(*cursor, &end, 10);
	if (end == *cursor) {
		parseError("expected number", line);
	}
	*cursor = end;
	return value;
}

// A shape header is "N:" and nothing else
static bool isShapeHeader(const char *line)
{
	const char *cursor = line;
	if (*cursor < '0' || *cursor > '9') {
		return false;
	}
	while (*cursor >= '0' && *cursor <= '9') {
		cursor++;
	}
	return cursor[0] == ':' && cursor[1] == '\0';
}

// Parse a shape starting at its "N:" header; returns the next unread row
static uint64_t parseShape(char **data, uint64_t rows, uint64_t row,
			   Puzzle *puzzle)
{
	const char *cursor = data[row];
	uint64_t index = parseNumber(&cursor, data[row]);
	if (index != puzzle->numberOfShapes) {
		parseError("shapes must be numbered 0, 1, 2, ...", data[row]);
	}
	if (puzzle->numberOfShapes == MAX_SHAPES) {
		parseError("too many shapes", data[row]);
	}
	Shape *shape = &puzzle->shapes[puzzle->numberOfShapes++];
	memset(shape, 0, sizeof(*shape));
	row++;

	while (row < rows && data[row][0] != '\0') {
		const char *line = data[row];
		uint64_t width = strlen(line);
		if (shape->height == 0) {
			shape->width = width;
		} else if (width != shape->width) {
			parseError("shape rows differ in width", line);
		}
		if (width > MAX_SHAPE_SIZE || shape->height == MAX_SHAPE_SIZE) {
			parseError("shape too large", line);
		}
		for (uint64_t col = 0; col < width; col++) {
			if (line[col] != '#' && line[col] != '.') {
				parseError("expected '#' or '.'", line);
			}
			shape->cells[shape->height][col] = line[col] == '#';
		}
		shape->height++;
		row++;
	}
	if (shape->height == 0) {
		parseError("empty shape", data[row - 1]);
	}
	return row;
}

// Parse "WxH: c0 c1 ..." with one count per shape
static void parseRegion(const char *line, const Puzzle *puzzle, Region *region)
{
	const char *cursor = line;
	memset(region, 0, sizeof(*region));
	region->width = parseNumber(&cursor, line);
	if (*cursor != 'x') {
		parseError("expected 'x'", line);
	}
	cursor++;
	region->height = parseNumber(&cursor, line);
	if (*cursor != ':') {
		parseError("expected ':'", line);
	}
	cursor++;
	for (uint64_t i = 0; i < puzzle->numberOfShapes; i++) {
		if (*cursor != ' ') {
			parseError("expected one count per shape", line);
		}
		cursor++;
		region->counts[i] = parseNumber(&cursor, line);
	}
	if (*cursor != '\0') {
		parseError("more counts than shapes", line);
	}
}

static void parseInput(char **data, uint64_t rows, Puzzle *puzzle)
{
	memset(puzzle, 0, sizeof(*puzzle));
	puzzle->regions = malloc(rows * sizeof(Region));
	if (puzzle->regions == NULL) {
		perror("Error allocating memory");
		exit(EXIT_FAILURE);
	}
	uint64_t row = 0;
	while (row < rows) {
		if (data[row][0] == '\0') {
			row++;
		} else if (isShapeHeader(data[row])) {
			if (puzzle->numberOfRegions > 0) {
				parseError("shape after regions", data[row]);
			}
			row = parseShape(data, rows, row, puzzle);
		} else {
			parseRegion(
				data[row], puzzle,
				&puzzle->regions[puzzle->numberOfRegions++]);
			row++;
		}
	}
}

int main(void)
{
	char *data[MAX_LINES];
	// Read file
	uint64_t rows = readFile("input.txt", data);
	// Parse data
	Puzzle puzzle;
	parseInput(data, rows, &puzzle);
	// Free memory
	for (uint64_t i = 0; i < rows; i++) {
		free(data[i]);
	}
	printf("Parsed %lu shapes and %lu regions\n", puzzle.numberOfShapes,
	       puzzle.numberOfRegions);
	// Free memory
	free(puzzle.regions);
	return 0;
}

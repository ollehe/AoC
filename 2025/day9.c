#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

static const uint64_t MAX_LINES = 4096;
static const uint64_t MAX_LINE_LENGTH = 4096;

// Position of a red tile
typedef struct {
	long long x;
	long long y;
} Tile;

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

static void parseInput(char **data, uint64_t rows, Tile **tiles)
{
	*tiles = malloc(rows * sizeof(Tile));
	if (*tiles == NULL) {
		perror("Error allocating memory");
		exit(EXIT_FAILURE);
	}
	for (uint64_t row = 0; row < rows; row++) {
		if (sscanf(data[row], "%lld,%lld", &(*tiles)[row].x,
			   &(*tiles)[row].y) != 2) {
			perror("Error parsing input");
			exit(EXIT_FAILURE);
		}
	}
}

// Area of the rectangle with a and b as opposite corners, inclusive
static long long computeArea(const Tile *a, const Tile *b)
{
	return (llabs(a->x - b->x) + 1) * (llabs(a->y - b->y) + 1);
}

static long long findLargestArea(Tile *tiles, uint64_t numberOfTiles)
{
	long long largestArea = 0;
	for (uint64_t i = 0; i < numberOfTiles; i++) {
		for (uint64_t j = i + 1; j < numberOfTiles; j++) {
			long long area = computeArea(&tiles[i], &tiles[j]);
			if (area > largestArea) {
				largestArea = area;
			}
		}
	}
	return largestArea;
}

static long long minimum(long long a, long long b)
{
	return a < b ? a : b;
}

static long long maximum(long long a, long long b)
{
	return a > b ? a : b;
}

// True if no boundary segment passes through the rectangle's strict interior
static bool rectangleInside(Tile *tiles, uint64_t numberOfTiles, long long minX,
			    long long maxX, long long minY, long long maxY)
{
	for (uint64_t k = 0; k < numberOfTiles; k++) {
		const Tile *a = &tiles[k];
		const Tile *b = &tiles[(k + 1) % numberOfTiles];
		long long segmentMinX = minimum(a->x, b->x);
		long long segmentMaxX = maximum(a->x, b->x);
		long long segmentMinY = minimum(a->y, b->y);
		long long segmentMaxY = maximum(a->y, b->y);
		if (segmentMaxX > minX && segmentMinX < maxX &&
		    segmentMaxY > minY && segmentMinY < maxY) {
			return false;
		}
	}
	return true;
}

static long long findLargestInsideArea(Tile *tiles, uint64_t numberOfTiles)
{
	long long largestArea = 0;
	for (uint64_t i = 0; i < numberOfTiles; i++) {
		for (uint64_t j = i + 1; j < numberOfTiles; j++) {
			long long area = computeArea(&tiles[i], &tiles[j]);
			if (area <= largestArea) {
				continue;
			}
			long long minX = minimum(tiles[i].x, tiles[j].x);
			long long maxX = maximum(tiles[i].x, tiles[j].x);
			long long minY = minimum(tiles[i].y, tiles[j].y);
			long long maxY = maximum(tiles[i].y, tiles[j].y);
			if (rectangleInside(tiles, numberOfTiles, minX, maxX,
					    minY, maxY)) {
				largestArea = area;
			}
		}
	}
	return largestArea;
}

int main(void)
{
	char *data[MAX_LINES];
	// Read file
	uint64_t rows = readFile("input.txt", data);
	// Parse data
	Tile *tiles;
	parseInput(data, rows, &tiles);
	// Free memory
	for (uint64_t i = 0; i < rows; i++) {
		free(data[i]);
	}
	printf("Part 1: %lld\n", findLargestArea(tiles, rows));
	printf("Part 2: %lld\n", findLargestInsideArea(tiles, rows));
	// Free memory
	free(tiles);
	return 0;
}

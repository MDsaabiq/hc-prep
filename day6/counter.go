package main

import (
	"fmt"
	"os"
	"strings"
	"sync"
)

// parseLevel pulls out INFO, WARN, or ERROR from one line (or "" for anything else).
func parseLevel(line string) string {
	words := strings.Fields(line)
	if len(words) == 0 {
		return ""
	}
	level := words[0]
	if level == "INFO" || level == "WARN" || level == "ERROR" {
		return level
	}
	return ""
}
func countFile(path string) (map[string]int, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return nil, fmt.Errorf("cannot open %s: %w", path, err)
	}

	counts := make(map[string]int)
	lines := strings.Split(string(data), "\n")

	for _, line := range lines {
		level := parseLevel(line)
		if level != "" {
			counts[level]++
		}
	}

	return counts, nil
}

func countAllFiles(files []string) (map[string]int, error) {
	total := map[string]int{
		"INFO":  0,
		"WARN":  0,
		"ERROR": 0,
	}

	var mu sync.Mutex
	var wg sync.WaitGroup
	var fileErr error

	for _, file := range files {
		path := file
		wg.Add(1)

		// Run one background worker per file
		go func() {
			defer wg.Done()

			// Step 1: Read and count this file in parallel (no lock needed)
			counts, err := countFile(path)

			// Step 2: Lock while adding into the shared total map
			mu.Lock()
			if err != nil {
				fileErr = err
			} else {
				total["INFO"] += counts["INFO"]
				total["WARN"] += counts["WARN"]
				total["ERROR"] += counts["ERROR"]
			}
			mu.Unlock()
		}()
	}

	wg.Wait() // Wait until every file is finished
	return total, fileErr
}
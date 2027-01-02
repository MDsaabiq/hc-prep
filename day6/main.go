
package main

import (
	"fmt"
	"os"
	"path/filepath"
)

func main() {
	// Automatically grab every .log file inside logs/
	files, err := filepath.Glob("logs/*.log")
	if err != nil || len(files) == 0 {
		fmt.Println("Error: no .log files found in logs/ folder")
		os.Exit(1)
	}

	// Count all files concurrently
	total, err := countAllFiles(files)
	if err != nil {
		fmt.Println("Error:", err)
		os.Exit(1)
	}

	fmt.Println("INFO:", total["INFO"])
	fmt.Println("WARN:", total["WARN"])
	fmt.Println("ERROR:", total["ERROR"])
}
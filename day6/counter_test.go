package main

import "testing"

// 1. Table test for parseLevel
func TestParseLevel(t *testing.T) {
	tests := []struct {
		name string
		line string
		want string
	}{
		{"info line", "INFO server started", "INFO"},
		{"warn with tab", "WARN\tslow query", "WARN"},
		{"error line", "ERROR deadlock", "ERROR"},
		{"ignore debug", "DEBUG trace info", ""},
		{"empty line", "   ", ""},
	}

	for _, tc := range tests {
		got := parseLevel(tc.line)
		if got != tc.want {
			t.Errorf("%s: got %q, want %q", tc.name, got, tc.want)
		}
	}
}

// 2. Test concurrent counting of all 3 log files + missing file error
func TestCountAllFiles(t *testing.T) {
	files := []string{"logs/app1.log", "logs/app2.log", "logs/app3.log"}

	total, err := countAllFiles(files)
	if err != nil {
		t.Fatalf("expected no error, got: %v", err)
	}

	if total["INFO"] != 5 || total["WARN"] != 3 || total["ERROR"] != 4 {
		t.Errorf("wrong counts: got %v, want INFO=5 WARN=3 ERROR=4", total)
	}

	// Missing file must return an error
	_, err = countAllFiles([]string{"logs/does_not_exist.log"})
	if err == nil {
		t.Error("expected error for missing file, got nil")
	}
}
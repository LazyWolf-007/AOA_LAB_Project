# Detect OS
UNAME_S := $(shell uname -s)

# Compiler settings
CC = gcc
CFLAGS = -fPIC -Wall -O2

# Output library name
ifeq ($(UNAME_S),Linux)
    LIB = algorithms.so
    LDFLAGS = -shared
endif
ifeq ($(UNAME_S),Darwin)
    LIB = algorithms.so
    LDFLAGS = -dynamiclib
endif
ifdef OS
    LIB = algorithms.dll
    LDFLAGS = -shared
endif

# Source files
SOURCES = greedy.c dp.c branch_bound.c tsp.c
OBJECTS = $(SOURCES:.c=.o)

# Build target
all: $(LIB)

$(LIB): $(OBJECTS)
	$(CC) $(LDFLAGS) -o $@ $^ -lm

%.o: %.c algorithms.h
	$(CC) $(CFLAGS) -c $< -o $@

clean:
	rm -f $(OBJECTS) $(LIB)

# Test target
test: $(LIB)
	$(CC) -o test_algorithms test.c -L. -lalgorithms
	./test_algorithms

.PHONY: all clean test

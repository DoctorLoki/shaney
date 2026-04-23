#!/usr/bin/python 
import os, sys, string, random, argparse

# Markov chain word generator.

# Map each context to {word->frequency}.
# 'contexts' is a frequency table, populated here.
# 'words' is an ordered list of words.
# 'n' is the number of words in each context window.
def build(contexts, words, n):
	context = words[:n]
	for word in words[n:]:
		key = tuple(context)
		wordfreq = contexts.get(key, {})
		wordfreq[word] = wordfreq.get(word, 0) + 1
		contexts[key] = wordfreq
		# print(key, word, wordfreq[word])
		context = context[1:] + [word]
		
# Generate semi-random output.
# Print a random starting point and continue from there.
# 'starters' is a list of possible starter contexts.
def generate(f, starters, contexts, max_words):
	context = random.choice(starters)
	f.write(" ".join(context))
	word_count = len(context)
	while word_count < max_words:
		key = tuple(context)
		wordfreq = contexts.get(key, {})
		if not wordfreq:
				break
		word = choose(wordfreq)
		f.write(" " + word)
		context = context[1:] + [word]
		word_count += 1
	f.write("\n")

# Randomly choose one word from a {word->frequency}
# dictionary, the choice being weighted by frequency.
def choose(wordfreq):
	# Calculate the total instances.
	total = 0
	for w,count in wordfreq.items():
			total += count
	# Choose a random instance.
	chosen = random.randint(1,total)
	# Walk through to find it.
	sofar = 0
	for word,count in wordfreq.items():
		sofar += count
		if chosen <= sofar:
			return word
	assert(0)

# Generate a semi-random sequence of words that
# mimic the probabilities of the input text.
def main():
	parser = argparse.ArgumentParser(description='Markov chain word generator.')
	parser.add_argument('--data-dir', default='data/', help='Directory containing input text files')
	parser.add_argument('--n', type=int, default=2, help='Number of words in each context window')
	parser.add_argument('--words', type=int, default=100, help='Maximum number of words to generate')
	parser.add_argument('--seed', type=int, help='Random seed for reproducible output')
	parser.add_argument('--output', default='output.txt', help='Output file name')
	args = parser.parse_args()

	if args.seed is not None:
		random.seed(args.seed)

	# Build the frequency table by reading the input text(s).
	contexts = {}
	starters = []

	for filename in sorted(os.listdir(args.data_dir)):
		print("Reading " + args.data_dir + filename)
		f = open(args.data_dir + filename, encoding="utf-8")
		words = f.read().split()
		if len(words) < args.n:
			continue
		starters.append(words[:args.n])
		build(contexts, words, args.n)

	if not starters:
		print("No valid starters found. Need at least one file with enough words.")
		return

	# Print words at random, starting at some initial context.
	print("Writing " + args.output)
	f = open(args.output, "w", encoding='utf-8')
	generate(f, starters, contexts, args.words)
	f.close()

if __name__ == '__main__':
	main()


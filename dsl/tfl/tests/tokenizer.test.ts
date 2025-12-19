import { expect } from 'chai';
import { TFLTokenizer } from '../src/tokenizer';

describe('TFLTokenizer', () => {
  let tokenizer: TFLTokenizer;

  beforeEach(() => {
    tokenizer = new TFLTokenizer();
  });

  describe('Basic Tokenization', () => {
    it('should tokenize simple keywords', () => {
      const input = 'ACTOR ROLE CONTEXT';
      const tokens = tokenizer.tokenize(input);

      expect(tokens).to.have.lengthOf(3);
      expect(tokens[0]).to.deep.equal({ type: 'KEYWORD', value: 'ACTOR' });
      expect(tokens[1]).to.deep.equal({ type: 'KEYWORD', value: 'ROLE' });
      expect(tokens[2]).to.deep.equal({ type: 'KEYWORD', value: 'CONTEXT' });
    });

    it('should tokenize strings', () => {
      const input = '"John Doe" "Manager"';
      const tokens = tokenizer.tokenize(input);

      expect(tokens).to.have.lengthOf(2);
      expect(tokens[0]).to.deep.equal({ type: 'STRING', value: 'John Doe' });
      expect(tokens[1]).to.deep.equal({ type: 'STRING', value: 'Manager' });
    });

    it('should tokenize numbers', () => {
      const input = '1.0 0.5 100';
      const tokens = tokenizer.tokenize(input);

      expect(tokens).to.have.lengthOf(3);
      expect(tokens[0]).to.deep.equal({ type: 'NUMBER', value: '1.0' });
      expect(tokens[1]).to.deep.equal({ type: 'NUMBER', value: '0.5' });
      expect(tokens[2]).to.deep.equal({ type: 'NUMBER', value: '100' });
    });

    it('should tokenize identifiers', () => {
      const input = 'AS A1 R1 C1';
      const tokens = tokenizer.tokenize(input);

      expect(tokens).to.have.lengthOf(4);
      expect(tokens[0]).to.deep.equal({ type: 'KEYWORD', value: 'AS' });
      expect(tokens[1]).to.deep.equal({ type: 'IDENTIFIER', value: 'A1' });
      expect(tokens[2]).to.deep.equal({ type: 'IDENTIFIER', value: 'R1' });
      expect(tokens[3]).to.deep.equal({ type: 'IDENTIFIER', value: 'C1' });
    });

    it('should tokenize punctuation', () => {
      const input = '{ } ( ) , . =';
      const tokens = tokenizer.tokenize(input);

      expect(tokens).to.have.lengthOf(7);
      expect(tokens[0]).to.deep.equal({ type: 'PUNCTUATION', value: '{' });
      expect(tokens[1]).to.deep.equal({ type: 'PUNCTUATION', value: '}' });
    });
  });

  describe('Complex Tokenization', () => {
    it('should tokenize complete ACTOR declaration', () => {
      const input = 'ACTOR "John" AS A1 { BASE_CAPACITY 1.0 RESILIENCE 0.7 }';
      const tokens = tokenizer.tokenize(input);

      expect(tokens).to.have.lengthOf(12);
      expect(tokens[0]).to.deep.equal({ type: 'KEYWORD', value: 'ACTOR' });
      expect(tokens[1]).to.deep.equal({ type: 'STRING', value: 'John' });
      expect(tokens[2]).to.deep.equal({ type: 'KEYWORD', value: 'AS' });
      expect(tokens[3]).to.deep.equal({ type: 'IDENTIFIER', value: 'A1' });
    });

    it('should handle comments', () => {
      const input = 'ACTOR "John" AS A1 // This is a comment\nROLE "Manager" AS R1';
      const tokens = tokenizer.tokenize(input);

      // Should ignore comments and continue tokenizing
      expect(tokens.length).to.be.greaterThan(5);
    });

    it('should handle multiline input', () => {
      const input = `ACTOR "John" AS A1 {
  BASE_CAPACITY 1.0
  RESILIENCE 0.7
}`;
      const tokens = tokenizer.tokenize(input);

      expect(tokens.length).to.be.greaterThan(8);
    });
  });

  describe('Error Handling', () => {
    it('should handle empty input', () => {
      const tokens = tokenizer.tokenize('');
      expect(tokens).to.have.lengthOf(0);
    });

    it('should handle whitespace-only input', () => {
      const tokens = tokenizer.tokenize('   \n\t   ');
      expect(tokens).to.have.lengthOf(0);
    });

    it('should handle invalid characters gracefully', () => {
      const input = 'ACTOR @#$% "John"';
      const tokens = tokenizer.tokenize(input);

      // Should still tokenize valid parts
      expect(tokens.length).to.be.at.least(2);
    });
  });

  describe('Performance', () => {
    it('should tokenize large input efficiently', () => {
      const largeInput = 'ACTOR "Test" AS A1 { BASE_CAPACITY 1.0 }\n'.repeat(1000);
      const startTime = Date.now();
      const tokens = tokenizer.tokenize(largeInput);
      const endTime = Date.now();

      expect(tokens.length).to.be.greaterThan(1000);
      expect(endTime - startTime).to.be.lessThan(1000); // Should complete in less than 1 second
    });
  });
});

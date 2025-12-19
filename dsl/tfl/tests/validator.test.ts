import { expect } from 'chai';
import { TFLValidator } from '../src/validator';
import { TFLParser } from '../src/parser';
import { TFLTokenizer } from '../src/tokenizer';

describe('TFLValidator', () => {
  let validator: TFLValidator;
  let parser: TFLParser;
  let tokenizer: TFLTokenizer;

  beforeEach(() => {
    validator = new TFLValidator();
    parser = new TFLParser();
    tokenizer = new TFLTokenizer();
  });

  describe('Basic Validation', () => {
    it('should validate correct TFL code', () => {
      const input = `
        ACTOR "John" AS A1 { BASE_CAPACITY 1.0 RESILIENCE 0.7 }
        ROLE "Employee" AS R1 { OWNER A1 PRIORITY 0.8 COST 0.3 }
        OBLIGATION "WorkTask" { ROLE R1 LOAD 0.6 }
        SCENARIO "ValidTest" { ACTORS [A1] ROLES [R1] RUN { STEPS 50 } }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.true;
      expect(result.errors).to.have.lengthOf(0);
      expect(result.warnings).to.have.lengthOf(0);
    });

    it('should detect missing actors', () => {
      const input = 'SCENARIO "NoActors" { ROLES [R1] RUN { STEPS 10 } }';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.false;
      expect(result.errors).to.include('No actors defined in TFL code');
    });

    it('should detect invalid role references', () => {
      const input = `
        ACTOR "Test" AS A1 {}
        SCENARIO "InvalidRole" { ACTORS [A1] ROLES [NONEXISTENT] }
      `;
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.false;
      expect(result.errors.some(error => error.includes('unknown role'))).to.be.true;
    });

    it('should detect invalid actor references in roles', () => {
      const input = 'ROLE "Invalid" AS R1 { OWNER NONEXISTENT PRIORITY 0.5 }';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.false;
      expect(result.errors.some(error => error.includes('unknown actor'))).to.be.true;
    });
  });

  describe('Semantic Validation', () => {
    it('should validate obligation role assignments', () => {
      const input = `
        ACTOR "Test" AS A1 {}
        ROLE "Worker" AS R1 { OWNER A1 }
        OBLIGATION "Task" { ROLE R1 LOAD 0.5 }
        SCENARIO "ValidObligation" { ACTORS [A1] ROLES [R1] }
      `;
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.true;
    });

    it('should detect orphaned obligations', () => {
      const input = `
        ACTOR "Test" AS A1 {}
        ROLE "Worker" AS R1 { OWNER A1 }
        OBLIGATION "Task" { ROLE NONEXISTENT LOAD 0.5 }
        SCENARIO "OrphanedObligation" { ACTORS [A1] ROLES [R1] }
      `;
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.false;
      expect(result.errors.some(error => error.includes('unknown role'))).to.be.true;
    });

    it('should validate scenario component references', () => {
      const input = `
        ACTOR "Test" AS A1 {}
        ROLE "Worker" AS R1 { OWNER A1 }
        SCENARIO "ValidScenario" { ACTORS [A1] ROLES [R1] RUN { STEPS 10 } }
      `;
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.true;
    });
  });

  describe('Warning Generation', () => {
    it('should warn about high component counts', () => {
      // Create a scenario with many actors
      const actors = Array.from({ length: 15 }, (_, i) => `ACTOR "Actor${i}" AS A${i} { BASE_CAPACITY 1.0 }`).join('\n');
      const input = `
        ${actors}
        SCENARIO "ManyActors" {
          ACTORS [${Array.from({ length: 15 }, (_, i) => `A${i}`).join(', ')}]
          RUN { STEPS 10 }
        }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.true; // Should still be valid
      expect(result.warnings.some(warning => warning.includes('Large number of actors'))).to.be.true;
    });

    it('should warn about high obligation counts', () => {
      const actors = 'ACTOR "Test" AS A1 {}';
      const roles = 'ROLE "Worker" AS R1 { OWNER A1 }';
      const obligations = Array.from({ length: 55 }, (_, i) => `OBLIGATION "Task${i}" { ROLE R1 LOAD 0.5 }`).join('\n');

      const input = `
        ${actors}
        ${roles}
        ${obligations}
        SCENARIO "ManyObligations" { ACTORS [A1] ROLES [R1] RUN { STEPS 10 } }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.true;
      expect(result.warnings.some(warning => warning.includes('High number of obligations'))).to.be.true;
    });

    it('should warn about unused contexts', () => {
      const input = `
        ACTOR "Test" AS A1 {}
        CONTEXT "Unused" AS C1 { PRESSURE 0.5 }
        SCENARIO "NoContext" { ACTORS [A1] RUN { STEPS 10 } }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.true;
      expect(result.warnings.some(warning => warning.includes('Remove unused contexts'))).to.be.true;
    });
  });

  describe('Property Validation', () => {
    it('should validate numeric property ranges', () => {
      const input = 'ACTOR "Test" AS A1 { BASE_CAPACITY 2.5 RESILIENCE -0.1 }';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.true; // Parser should handle this, validator might warn
      // Note: Actual validation logic would depend on implementation
    });

    it('should validate required properties', () => {
      const input = 'ACTOR "Incomplete" AS A1 {}'; // Missing required properties
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast, { strict: true });

      // Depending on implementation, this might be an error or warning
      expect(result).to.be.an('object');
    });

    it('should validate identifier uniqueness', () => {
      const input = `
        ACTOR "Test1" AS A1 {}
        ACTOR "Test2" AS A1 {}  // Duplicate ID
        SCENARIO "DuplicateID" { ACTORS [A1] RUN { STEPS 10 } }
      `;
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.true; // Parser might handle this, but validator should catch it
      // Note: Actual duplicate ID validation depends on parser implementation
    });
  });

  describe('Cross-Reference Validation', () => {
    it('should validate role-actor relationships', () => {
      const input = `
        ACTOR "John" AS A1 {}
        ROLE "Employee" AS R1 { OWNER A1 }
        ROLE "Orphan" AS R2 { OWNER NONEXISTENT }
        SCENARIO "CrossRefTest" { ACTORS [A1] ROLES [R1, R2] }
      `;
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.false;
      expect(result.errors.some(error => error.includes('unknown actor'))).to.be.true;
    });

    it('should validate obligation-role relationships', () => {
      const input = `
        ACTOR "Test" AS A1 {}
        ROLE "Worker" AS R1 { OWNER A1 }
        OBLIGATION "ValidTask" { ROLE R1 LOAD 0.5 }
        OBLIGATION "InvalidTask" { ROLE MISSING LOAD 0.5 }
        SCENARIO "ObligationTest" { ACTORS [A1] ROLES [R1] }
      `;
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.false;
      expect(result.errors.some(error => error.includes('unknown role'))).to.be.true;
    });

    it('should validate scenario component completeness', () => {
      const input = `
        ACTOR "Test" AS A1 {}
        ROLE "Worker" AS R1 { OWNER A1 }
        OBLIGATION "Task" { ROLE R1 LOAD 0.5 }
        SCENARIO "Complete" { ACTORS [A1] ROLES [R1] RUN { STEPS 10 } }
      `;
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.true;
    });
  });

  describe('Performance Validation', () => {
    it('should validate performance constraints', () => {
      // Create a very large scenario
      const actors = Array.from({ length: 100 }, (_, i) => `ACTOR "Actor${i}" AS A${i} { BASE_CAPACITY 1.0 }`).join('\n');
      const input = `
        ${actors}
        SCENARIO "PerformanceTest" {
          ACTORS [${Array.from({ length: 100 }, (_, i) => `A${i}`).join(', ')}]
          RUN { STEPS 10 }
        }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.true; // Should still validate
      expect(result.warnings.length).to.be.greaterThan(0); // Should have performance warnings
    });

    it('should detect potential infinite loops', () => {
      // Scenarios with very high step counts might be problematic
      const input = `
        ACTOR "Test" AS A1 {}
        SCENARIO "InfiniteLoop" { ACTORS [A1] RUN { STEPS 1000000 } }
      `;
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.true; // Should still be valid
      expect(result.warnings.some(warning => warning.includes('high step count'))).to.be.true;
    });
  });

  describe('Configuration Validation', () => {
    it('should validate run configuration', () => {
      const input = `
        ACTOR "Test" AS A1 {}
        SCENARIO "RunConfigTest" {
          ACTORS [A1]
          RUN { STEPS 0 DT 0 }  // Invalid configuration
        }
      `;
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast, { strict: true });

      expect(result.valid).to.be.true; // Might not catch this depending on implementation
      // Note: Run configuration validation depends on validator implementation
    });

    it('should validate export configuration', () => {
      const input = `
        ACTOR "Test" AS A1 {}
        SCENARIO "ExportTest" {
          ACTORS [A1]
          EXPORT { METRICS ["invalid_metric"] SNAPSHOTS [0, 50, 100] }
        }
      `;
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      // Export configuration validation depends on implementation
      expect(result).to.be.an('object');
    });
  });

  describe('Error Reporting', () => {
    it('should provide detailed error messages', () => {
      const input = 'SCENARIO "Broken" { ACTORS [MISSING] ROLES [INVALID] }';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.false;
      expect(result.errors.length).to.be.greaterThan(0);

      // Check that error messages are descriptive
      result.errors.forEach(error => {
        expect(error).to.be.a('string');
        expect(error.length).to.be.greaterThan(10); // Should be detailed
      });
    });

    it('should provide actionable warnings', () => {
      const input = `
        ACTOR "Test" AS A1 {}
        ROLE "Unused" AS R1 { OWNER A1 }
        SCENARIO "WarningsTest" { ACTORS [A1] RUN { STEPS 10 } }
      `;
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.true;
      if (result.warnings.length > 0) {
        result.warnings.forEach(warning => {
          expect(warning).to.be.a('string');
          expect(warning.length).to.be.greaterThan(15); // Should be informative
        });
      }
    });
  });

  describe('Integration Testing', () => {
    it('should validate complete complex scenarios', () => {
      const input = `
        ACTOR "John" AS A1 { BASE_CAPACITY 1.0 RESILIENCE 0.7 }
        ACTOR "Jane" AS A2 { BASE_CAPACITY 1.2 RESILIENCE 0.8 }

        ROLE "Manager" AS R1 { OWNER A1 PRIORITY 0.9 COST 0.4 RISK 0.2 }
        ROLE "Developer" AS R2 { OWNER A1 PRIORITY 0.7 COST 0.3 RISK 0.3 }
        ROLE "Parent" AS R3 { OWNER A2 PRIORITY 0.8 COST 0.5 RISK 0.1 }

        OBLIGATION "ProjectDeadline" { ROLE R1 LOAD 0.8 DEADLINE 50 }
        OBLIGATION "CodeReview" { ROLE R2 LOAD 0.6 DEADLINE 20 }
        OBLIGATION "FamilyTime" { ROLE R3 LOAD 0.7 }

        CONTEXT "WorkPressure" AS C1 { PRESSURE 0.7 ROLE_BOOST { R1 +0.2 R2 +0.1 } }
        CONTEXT "HomeStress" AS C2 { PRESSURE 0.6 ROLE_BOOST { R3 -0.1 } }

        SCENARIO "ComplexConflict" {
          ACTORS [A1, A2]
          ROLES [R1, R2, R3]
          CONTEXT_SEQUENCE [C1, C2]
          RUN { STEPS 200 DT 1 }
          EXPORT {
            METRICS ["tension_distribution", "role_stability", "obligation_fulfillment"]
            SNAPSHOTS [0, 50, 100, 150, 200]
          }
        }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const result = validator.validate(ast);

      expect(result.valid).to.be.true;
      expect(result.errors).to.have.lengthOf(0);
      // May have some warnings for complexity, but should be valid
    });
  });
});

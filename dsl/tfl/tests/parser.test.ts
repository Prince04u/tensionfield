import { expect } from 'chai';
import { TFLParser } from '../src/parser';
import { TFLTokenizer } from '../src/tokenizer';

describe('TFLParser', () => {
  let parser: TFLParser;
  let tokenizer: TFLTokenizer;

  beforeEach(() => {
    parser = new TFLParser();
    tokenizer = new TFLTokenizer();
  });

  describe('Basic Parsing', () => {
    it('should parse simple ACTOR declaration', () => {
      const input = 'ACTOR "John" AS A1 { BASE_CAPACITY 1.0 RESILIENCE 0.7 }';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);

      expect(ast.actors).to.have.property('A1');
      expect(ast.actors.A1.name).to.equal('John');
      expect(ast.actors.A1.properties.base_capacity).to.equal(1.0);
      expect(ast.actors.A1.properties.resilience).to.equal(0.7);
    });

    it('should parse ROLE declaration', () => {
      const input = 'ROLE "Manager" AS R1 { OWNER A1 PRIORITY 0.8 COST 0.3 }';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);

      expect(ast.roles).to.have.property('R1');
      expect(ast.roles.R1.name).to.equal('Manager');
      expect(ast.roles.R1.properties.owner).to.equal('A1');
      expect(ast.roles.R1.properties.priority).to.equal(0.8);
      expect(ast.roles.R1.properties.cost).to.equal(0.3);
    });

    it('should parse CONTEXT declaration', () => {
      const input = 'CONTEXT "WorkDeadline" AS C1 { PRESSURE 0.8 }';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);

      expect(ast.contexts).to.have.property('C1');
      expect(ast.contexts.C1.name).to.equal('WorkDeadline');
      expect(ast.contexts.C1.properties.pressure).to.equal(0.8);
    });

    it('should parse OBLIGATION declaration', () => {
      const input = 'OBLIGATION "CompleteReport" { ROLE R1 LOAD 0.6 DEADLINE 10 }';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);

      expect(ast.obligations).to.have.property('obl_0'); // Generated ID
      const obligation = Object.values(ast.obligations)[0];
      expect(obligation.name).to.equal('CompleteReport');
      expect(obligation.role).to.equal('R1');
      expect(obligation.properties.load).to.equal(0.6);
      expect(obligation.properties.deadline).to.equal(10);
    });
  });

  describe('Complex Parsing', () => {
    it('should parse complete scenario', () => {
      const input = `
        ACTOR "John" AS A1 { BASE_CAPACITY 1.0 RESILIENCE 0.7 }
        ROLE "Employee" AS R1 { OWNER A1 PRIORITY 0.8 COST 0.3 }
        ROLE "Parent" AS R2 { OWNER A1 PRIORITY 0.9 COST 0.4 }
        OBLIGATION "WorkTask" { ROLE R1 LOAD 0.6 DEADLINE 10 }
        OBLIGATION "FamilyTime" { ROLE R2 LOAD 0.5 }
        CONTEXT "Deadline" AS C1 { PRESSURE 0.8 ROLE_BOOST { R1 +0.2 } }
        SCENARIO "ConflictTest" {
          ACTORS [A1]
          ROLES [R1, R2]
          CONTEXT_SEQUENCE [C1]
          RUN { STEPS 100 DT 1 }
          EXPORT { METRICS ["tension_distribution"] SNAPSHOTS [0, 50, 100] }
        }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);

      // Check all components are parsed
      expect(Object.keys(ast.actors)).to.have.lengthOf(1);
      expect(Object.keys(ast.roles)).to.have.lengthOf(2);
      expect(Object.keys(ast.obligations)).to.have.lengthOf(2);
      expect(Object.keys(ast.contexts)).to.have.lengthOf(1);
      expect(Object.keys(ast.scenarios)).to.have.lengthOf(1);

      // Check scenario details
      const scenario = Object.values(ast.scenarios)[0];
      expect(scenario.name).to.equal('ConflictTest');
      expect(scenario.actors).to.deep.equal(['A1']);
      expect(scenario.roles).to.deep.equal(['R1', 'R2']);
      expect(scenario.context_sequence).to.deep.equal(['C1']);
      expect(scenario.run_config.steps).to.equal(100);
      expect(scenario.run_config.dt).to.equal(1);
    });

    it('should parse context with role boosts', () => {
      const input = 'CONTEXT "HighPressure" AS C1 { PRESSURE 0.9 ROLE_BOOST { R1 +0.3 R2 -0.1 } }';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);

      const context = ast.contexts.C1;
      expect(context.properties.pressure).to.equal(0.9);
      expect(context.role_boosts).to.deep.equal({ R1: 0.3, R2: -0.1 });
    });

    it('should handle multiple scenarios', () => {
      const input = `
        ACTOR "Test" AS A1 {}
        SCENARIO "Scenario1" { ACTORS [A1] RUN { STEPS 50 } }
        SCENARIO "Scenario2" { ACTORS [A1] RUN { STEPS 100 } }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);

      expect(Object.keys(ast.scenarios)).to.have.lengthOf(2);
      const scenarios = Object.values(ast.scenarios);
      expect(scenarios[0].name).to.equal('Scenario1');
      expect(scenarios[1].name).to.equal('Scenario2');
    });
  });

  describe('Error Handling', () => {
    it('should handle incomplete declarations', () => {
      const input = 'ACTOR "John" AS';
      const tokens = tokenizer.tokenize(input);

      expect(() => parser.parse(tokens)).to.throw();
    });

    it('should handle missing braces', () => {
      const input = 'ACTOR "John" AS A1 BASE_CAPACITY 1.0';
      const tokens = tokenizer.tokenize(input);

      expect(() => parser.parse(tokens)).to.throw();
    });

    it('should handle invalid property values', () => {
      const input = 'ACTOR "John" AS A1 { BASE_CAPACITY "invalid" }';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);

      // Should still parse but with string value
      expect(ast.actors.A1.properties.base_capacity).to.equal('invalid');
    });
  });

  describe('AST Structure', () => {
    it('should create properly structured AST', () => {
      const input = 'ACTOR "Test" AS A1 {}';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);

      expect(ast).to.have.property('actors');
      expect(ast).to.have.property('roles');
      expect(ast).to.have.property('contexts');
      expect(ast).to.have.property('obligations');
      expect(ast).to.have.property('scenarios');

      expect(ast.actors).to.be.an('object');
      expect(ast.roles).to.be.an('object');
      expect(ast.contexts).to.be.an('object');
      expect(ast.obligations).to.be.an('object');
      expect(ast.scenarios).to.be.an('object');
    });

    it('should assign unique IDs to obligations', () => {
      const input = `
        OBLIGATION "Task1" { ROLE R1 LOAD 0.5 }
        OBLIGATION "Task2" { ROLE R1 LOAD 0.6 }
      `;
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);

      const obligationIds = Object.keys(ast.obligations);
      expect(obligationIds).to.have.lengthOf(2);
      expect(obligationIds[0]).to.not.equal(obligationIds[1]);
    });
  });

  describe('Performance', () => {
    it('should parse large AST efficiently', () => {
      const actors = Array.from({ length: 50 }, (_, i) => `ACTOR "Actor${i}" AS A${i} { BASE_CAPACITY 1.0 }`).join('\n');
      const input = actors;

      const startTime = Date.now();
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const endTime = Date.now();

      expect(Object.keys(ast.actors)).to.have.lengthOf(50);
      expect(endTime - startTime).to.be.lessThan(1000); // Should complete in less than 1 second
    });
  });
});

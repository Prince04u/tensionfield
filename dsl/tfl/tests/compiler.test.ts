import { expect } from 'chai';
import { TFLCompiler } from '../src/compiler';
import { TFLParser } from '../src/parser';
import { TFLTokenizer } from '../src/tokenizer';

describe('TFLCompiler', () => {
  let compiler: TFLCompiler;
  let parser: TFLParser;
  let tokenizer: TFLTokenizer;

  beforeEach(() => {
    compiler = new TFLCompiler();
    parser = new TFLParser();
    tokenizer = new TFLTokenizer();
  });

  describe('Basic Compilation', () => {
    it('should compile simple scenario', () => {
      const input = `
        ACTOR "John" AS A1 { BASE_CAPACITY 1.0 RESILIENCE 0.7 }
        ROLE "Employee" AS R1 { OWNER A1 PRIORITY 0.8 COST 0.3 }
        OBLIGATION "WorkTask" { ROLE R1 LOAD 0.6 DEADLINE 10 }
        SCENARIO "SimpleTest" {
          ACTORS [A1]
          ROLES [R1]
          RUN { STEPS 50 DT 1 }
        }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const compiled = compiler.compile(ast);

      expect(compiled).to.have.property('name', 'SimpleTest');
      expect(compiled).to.have.property('actor');
      expect(compiled.actor.name).to.equal('John');
      expect(compiled).to.have.property('roles');
      expect(compiled.roles).to.have.lengthOf(1);
      expect(compiled.roles[0].name).to.equal('Employee');
      expect(compiled).to.have.property('obligations');
      expect(compiled.obligations).to.have.lengthOf(1);
      expect(compiled).to.have.property('max_steps', 50);
      expect(compiled).to.have.property('dt', 1);
    });

    it('should compile actor properties correctly', () => {
      const input = 'ACTOR "Test" AS A1 { BASE_CAPACITY 1.5 RESILIENCE 0.8 }';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const compiled = compiler.compile(ast);

      expect(compiled.actor.base_capacity).to.equal(1.5);
      expect(compiled.actor.resilience).to.equal(0.8);
    });

    it('should compile role properties correctly', () => {
      const input = 'ROLE "Manager" AS R1 { OWNER A1 PRIORITY 0.9 COST 0.4 RISK 0.2 }';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const compiled = compiler.compile(ast);

      const role = compiled.roles[0];
      expect(role.name).to.equal('Manager');
      expect(role.priority).to.equal(0.9);
      expect(role.cost_factor).to.equal(0.4);
      expect(role.risk_level).to.equal(0.2);
    });

    it('should compile obligation properties correctly', () => {
      const input = 'OBLIGATION "Task" { ROLE R1 LOAD 0.7 DEADLINE 20 }';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const compiled = compiler.compile(ast);

      const obligation = compiled.obligations[0];
      expect(obligation.name).to.equal('Task');
      expect(obligation.load).to.equal(0.7);
      expect(obligation.deadline).to.equal(20);
      expect(obligation.assigned_roles).to.deep.equal(['R1']);
    });
  });

  describe('Complex Compilation', () => {
    it('should compile multi-role scenario', () => {
      const input = `
        ACTOR "John" AS A1 { BASE_CAPACITY 1.0 }
        ROLE "Employee" AS R1 { OWNER A1 PRIORITY 0.7 COST 0.3 }
        ROLE "Parent" AS R2 { OWNER A1 PRIORITY 0.8 COST 0.4 }
        ROLE "Friend" AS R3 { OWNER A1 PRIORITY 0.5 COST 0.2 }
        OBLIGATION "Work" { ROLE R1 LOAD 0.6 }
        OBLIGATION "Family" { ROLE R2 LOAD 0.5 }
        OBLIGATION "Social" { ROLE R3 LOAD 0.4 }
        SCENARIO "MultiRole" {
          ACTORS [A1]
          ROLES [R1, R2, R3]
          RUN { STEPS 100 DT 1 }
        }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const compiled = compiler.compile(ast);

      expect(compiled.roles).to.have.lengthOf(3);
      expect(compiled.obligations).to.have.lengthOf(3);
      expect(compiled.max_steps).to.equal(100);
    });

    it('should compile context with role boosts', () => {
      const input = `
        ACTOR "Test" AS A1 {}
        ROLE "Worker" AS R1 { OWNER A1 PRIORITY 0.5 }
        CONTEXT "Deadline" AS C1 {
          PRESSURE 0.8
          ROLE_BOOST { R1 +0.3 }
        }
        SCENARIO "ContextTest" {
          ACTORS [A1]
          ROLES [R1]
          CONTEXT_SEQUENCE [C1]
        }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const compiled = compiler.compile(ast);

      expect(compiled.contexts).to.have.lengthOf(1);
      const context = compiled.contexts[0];
      expect(context.pressure).to.equal(0.8);
      expect(context.role_boosts).to.deep.equal({ R1: 0.3 });
    });

    it('should compile export configuration', () => {
      const input = `
        ACTOR "Test" AS A1 {}
        SCENARIO "ExportTest" {
          ACTORS [A1]
          EXPORT {
            METRICS ["tension_distribution", "role_stability"]
            SNAPSHOTS [0, 25, 50, 75, 100]
          }
        }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const compiled = compiler.compile(ast);

      expect(compiled.export_config).to.exist;
      expect(compiled.export_config.metrics).to.deep.equal(["tension_distribution", "role_stability"]);
      expect(compiled.export_config.snapshots).to.deep.equal([0, 25, 50, 75, 100]);
    });
  });

  describe('Optimization', () => {
    it('should apply basic optimizations', () => {
      const input = `
        ACTOR "Test" AS A1 { BASE_CAPACITY 1.0 }
        ROLE "HighPriority" AS R1 { OWNER A1 PRIORITY 0.9 COST 0.5 }
        ROLE "LowPriority" AS R2 { OWNER A1 PRIORITY 0.1 COST 0.1 }
        SCENARIO "OptimizationTest" {
          ACTORS [A1]
          ROLES [R1, R2]
        }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const compiled = compiler.compile(ast, { optimize: true });

      // Check if priorities are optimized (normalized)
      const totalPriority = compiled.roles.reduce((sum: number, role: any) => sum + role.priority, 0);
      expect(totalPriority).to.be.closeTo(1.0, 0.01);
    });

    it('should optimize obligation loads', () => {
      const input = `
        ROLE "Test" AS R1 { OWNER A1 }
        OBLIGATION "HeavyTask" { ROLE R1 LOAD 0.9 }
        SCENARIO "LoadTest" {
          ROLES [R1]
        }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const compiled = compiler.compile(ast, { optimize: true });

      const obligation = compiled.obligations[0];
      expect(obligation.load).to.be.at.most(0.8); // Should be optimized down
    });
  });

  describe('Error Handling', () => {
    it('should handle missing scenario', () => {
      const input = 'ACTOR "Test" AS A1 {}';
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);

      expect(() => compiler.compile(ast)).to.throw();
    });

    it('should handle invalid references', () => {
      const input = `
        SCENARIO "InvalidTest" {
          ACTORS [NONEXISTENT]
          ROLES [INVALID]
        }
      `;
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);

      expect(() => compiler.compile(ast)).to.throw();
    });

    it('should handle malformed AST', () => {
      const malformedAst = { invalid: 'structure' };

      expect(() => compiler.compile(malformedAst)).to.throw();
    });
  });

  describe('Code Generation', () => {
    it('should generate executable JavaScript code', () => {
      const input = `
        ACTOR "Test" AS A1 { BASE_CAPACITY 1.0 }
        SCENARIO "CodeGenTest" { ACTORS [A1] RUN { STEPS 10 } }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const compiled = compiler.compile(ast, { target: 'javascript' });

      expect(compiled).to.have.property('executable_code');
      expect(compiled.executable_code).to.be.a('string');
      expect(compiled.executable_code.length).to.be.greaterThan(0);
    });

    it('should generate Python executable code', () => {
      const input = `
        ACTOR "Test" AS A1 { BASE_CAPACITY 1.0 }
        SCENARIO "PythonTest" { ACTORS [A1] RUN { STEPS 10 } }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const compiled = compiler.compile(ast, { target: 'python' });

      expect(compiled).to.have.property('executable_code');
      expect(compiled.executable_code).to.include('def'); // Should contain Python function definitions
    });
  });

  describe('Performance', () => {
    it('should compile large scenarios efficiently', () => {
      // Generate a large scenario with many components
      const actors = Array.from({ length: 20 }, (_, i) => `ACTOR "Actor${i}" AS A${i} { BASE_CAPACITY 1.0 }`).join('\n');
      const roles = Array.from({ length: 40 }, (_, i) => `ROLE "Role${i}" AS R${i} { OWNER A0 PRIORITY 0.5 COST 0.3 }`).join('\n');
      const obligations = Array.from({ length: 30 }, (_, i) => `OBLIGATION "Obl${i}" { ROLE R0 LOAD 0.5 }`).join('\n');

      const input = `
        ${actors}
        ${roles}
        ${obligations}
        SCENARIO "LargeTest" {
          ACTORS [${Array.from({ length: 20 }, (_, i) => `A${i}`).join(', ')}]
          ROLES [${Array.from({ length: 40 }, (_, i) => `R${i}`).join(', ')}]
          RUN { STEPS 100 }
        }
      `;

      const startTime = Date.now();
      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);
      const compiled = compiler.compile(ast);
      const endTime = Date.now();

      expect(Object.keys(ast.actors)).to.have.lengthOf(20);
      expect(Object.keys(ast.roles)).to.have.lengthOf(40);
      expect(Object.keys(ast.obligations)).to.have.lengthOf(30);
      expect(endTime - startTime).to.be.lessThan(2000); // Should complete in less than 2 seconds
    });
  });

  describe('Validation Integration', () => {
    it('should integrate with validation results', () => {
      const input = `
        ACTOR "Valid" AS A1 { BASE_CAPACITY 1.0 }
        ROLE "Invalid" AS R1 { OWNER NONEXISTENT PRIORITY 0.5 }
        SCENARIO "ValidationTest" { ACTORS [A1] ROLES [R1] }
      `;

      const tokens = tokenizer.tokenize(input);
      const ast = parser.parse(tokens);

      // Should still compile but with warnings/errors
      const compiled = compiler.compile(ast, { validate: true });

      expect(compiled).to.have.property('validation_warnings');
      expect(compiled.validation_warnings.length).to.be.greaterThan(0);
    });
  });
});

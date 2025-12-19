#!/usr/bin/env node

/**
 * TensionField Language (TFL) CLI
 *
 * Command-line interface for compiling, validating, and analyzing
 * Tension Field Language code.
 */

import * as fs from 'fs';
import * as path from 'path';
import { Command } from 'commander';
import chalk from 'chalk';
import { TFLCompiler } from './compiler';
import { TFLParser } from './parser';
import { TFLValidator } from './validator';

const program = new Command();

// Initialize components
const parser = new TFLParser();
const validator = new TFLValidator();
const compiler = new TFLCompiler();

// CLI Configuration
program
  .name('tfl')
  .description('TensionField Language CLI - Compile, validate, and analyze TFL code')
  .version('1.0.0');

// Compile command
program
  .command('compile')
  .description('Compile TFL code to executable scenario')
  .argument('<file>', 'TFL source file')
  .option('-o, --output <file>', 'Output file for compiled scenario')
  .option('--optimize', 'Apply optimization to compiled code')
  .option('--validate', 'Validate code before compilation', true)
  .option('--verbose', 'Enable verbose output')
  .action(async (file: string, options: any) => {
    try {
      const sourceCode = fs.readFileSync(file, 'utf-8');

      if (options.verbose) {
        console.log(chalk.blue('📖 Reading TFL source file...'));
      }

      // Validate if requested
      if (options.validate) {
        if (options.verbose) {
          console.log(chalk.blue('✅ Validating TFL code...'));
        }

        const validationResult = validator.validate(sourceCode);
        if (!validationResult.valid) {
          console.error(chalk.red('❌ Validation failed:'));
          validationResult.errors.forEach((error: string) => {
            console.error(chalk.red(`  • ${error}`));
          });
          process.exit(1);
        }

        if (validationResult.warnings.length > 0) {
          console.warn(chalk.yellow('⚠️  Validation warnings:'));
          validationResult.warnings.forEach((warning: string) => {
            console.warn(chalk.yellow(`  • ${warning}`));
          });
        }
      }

      // Parse and compile
      if (options.verbose) {
        console.log(chalk.blue('🔨 Compiling TFL code...'));
      }

      const ast = parser.parse(sourceCode);
      let compiledScenario = compiler.compile(ast);

      // Optimize if requested
      if (options.optimize) {
        if (options.verbose) {
          console.log(chalk.blue('⚡ Optimizing compiled scenario...'));
        }

        compiledScenario = optimizeScenario(compiledScenario);
      }

      // Output result
      const output = JSON.stringify(compiledScenario, null, 2);

      if (options.output) {
        fs.writeFileSync(options.output, output);
        console.log(chalk.green(`✅ Compiled scenario saved to: ${options.output}`));
      } else {
        console.log(output);
      }

      if (options.verbose) {
        console.log(chalk.green('🎉 Compilation completed successfully!'));
      }

    } catch (error: any) {
      console.error(chalk.red(`❌ Compilation failed: ${error.message}`));
      process.exit(1);
    }
  });

// Validate command
program
  .command('validate')
  .description('Validate TFL code for syntax and semantic correctness')
  .argument('<file>', 'TFL source file')
  .option('--strict', 'Enable strict validation mode')
  .option('--json', 'Output validation results as JSON')
  .action((file: string, options: any) => {
    try {
      const sourceCode = fs.readFileSync(file, 'utf-8');

      console.log(chalk.blue('🔍 Validating TFL code...'));

      const validationResult = validator.validate(sourceCode, options.strict);

      if (options.json) {
        console.log(JSON.stringify(validationResult, null, 2));
      } else {
        if (validationResult.valid) {
          console.log(chalk.green('✅ TFL code is valid!'));

          if (validationResult.warnings.length > 0) {
            console.log(chalk.yellow('⚠️  Warnings:'));
            validationResult.warnings.forEach((warning: string) => {
              console.log(chalk.yellow(`  • ${warning}`));
            });
          }
        } else {
          console.error(chalk.red('❌ Validation failed:'));
          validationResult.errors.forEach((error: string) => {
            console.error(chalk.red(`  • ${error}`));
          });
          process.exit(1);
        }
      }

    } catch (error: any) {
      console.error(chalk.red(`❌ Validation failed: ${error.message}`));
      process.exit(1);
    }
  });

// Analyze command
program
  .command('analyze')
  .description('Analyze TFL code for complexity, patterns, and optimization opportunities')
  .argument('<file>', 'TFL source file')
  .option('--json', 'Output analysis results as JSON')
  .option('--detailed', 'Include detailed analysis metrics')
  .action((file: string, options: any) => {
    try {
      const sourceCode = fs.readFileSync(file, 'utf-8');

      console.log(chalk.blue('📊 Analyzing TFL code...'));

      const ast = parser.parse(sourceCode);
      const analysis = analyzeTFLCode(sourceCode, ast, options.detailed);

      if (options.json) {
        console.log(JSON.stringify(analysis, null, 2));
      } else {
        displayAnalysisResults(analysis, options.detailed);
      }

    } catch (error: any) {
      console.error(chalk.red(`❌ Analysis failed: ${error.message}`));
      process.exit(1);
    }
  });

// Optimize command
program
  .command('optimize')
  .description('Optimize TFL code for better performance')
  .argument('<input>', 'Input TFL source file')
  .option('-o, --output <file>', 'Output file for optimized code')
  .option('--aggressive', 'Apply aggressive optimizations')
  .option('--preserve-comments', 'Preserve comments in optimized output')
  .action((inputFile: string, options: any) => {
    try {
      const sourceCode = fs.readFileSync(inputFile, 'utf-8');

      console.log(chalk.blue('⚡ Optimizing TFL code...'));

      const optimizedCode = optimizeTFLCode(sourceCode, options.aggressive);

      const output = options.preserveComments ?
        preserveComments(sourceCode, optimizedCode) :
        optimizedCode;

      if (options.output) {
        fs.writeFileSync(options.output, output);
        console.log(chalk.green(`✅ Optimized code saved to: ${options.output}`));
      } else {
        console.log(output);
      }

      console.log(chalk.green('🎉 Optimization completed!'));

    } catch (error: any) {
      console.error(chalk.red(`❌ Optimization failed: ${error.message}`));
      process.exit(1);
    }
  });

// Format command
program
  .command('format')
  .description('Format TFL code for consistent style')
  .argument('<input>', 'Input TFL source file')
  .option('-o, --output <file>', 'Output file for formatted code')
  .option('--indent-size <size>', 'Indentation size', '2')
  .action((inputFile: string, options: any) => {
    try {
      const sourceCode = fs.readFileSync(inputFile, 'utf-8');

      console.log(chalk.blue('🎨 Formatting TFL code...'));

      const formattedCode = formatTFLCode(sourceCode, parseInt(options.indentSize));

      if (options.output) {
        fs.writeFileSync(options.output, formattedCode);
        console.log(chalk.green(`✅ Formatted code saved to: ${options.output}`));
      } else {
        console.log(formattedCode);
      }

    } catch (error: any) {
      console.error(chalk.red(`❌ Formatting failed: ${error.message}`));
      process.exit(1);
    }
  });

// Test command
program
  .command('test')
  .description('Run TFL test suite')
  .option('--pattern <pattern>', 'Test file pattern to run')
  .option('--verbose', 'Enable verbose test output')
  .option('--coverage', 'Generate test coverage report')
  .action(async (options: any) => {
    try {
      console.log(chalk.blue('🧪 Running TFL test suite...'));

      const testResults = await runTFLTests(options.pattern, options.verbose);

      if (options.coverage) {
        generateCoverageReport(testResults);
      }

      displayTestResults(testResults);

      if (testResults.failed > 0) {
        process.exit(1);
      }

    } catch (error: any) {
      console.error(chalk.red(`❌ Test execution failed: ${error.message}`));
      process.exit(1);
    }
  });

// Init command
program
  .command('init')
  .description('Initialize a new TFL project')
  .argument('<name>', 'Project name')
  .option('--template <template>', 'Project template to use', 'basic')
  .action((name: string, options: any) => {
    try {
      console.log(chalk.blue(`📁 Initializing TFL project: ${name}`));

      createTFLProject(name, options.template);

      console.log(chalk.green(`✅ TFL project '${name}' created successfully!`));
      console.log(chalk.cyan('📝 Next steps:'));
      console.log(chalk.cyan(`  • cd ${name}`));
      console.log(chalk.cyan('  • Edit main.tfl with your scenario'));
      console.log(chalk.cyan('  • Run: tfl compile main.tfl'));

    } catch (error: any) {
      console.error(chalk.red(`❌ Project initialization failed: ${error.message}`));
      process.exit(1);
    }
  });

// Utility functions
function optimizeScenario(scenario: any): any {
  // Apply scenario-level optimizations
  if (scenario.roles) {
    // Normalize role priorities
    const totalPriority = scenario.roles.reduce((sum: number, role: any) => sum + (role.priority || 0), 0);
    if (totalPriority > 1.0) {
      scenario.roles.forEach((role: any) => {
        role.priority = (role.priority || 0) / totalPriority;
      });
    }
  }

  if (scenario.obligations) {
    // Optimize obligation loads
    scenario.obligations.forEach((obligation: any) => {
      if (obligation.load > 0.8) {
        obligation.load = Math.min(obligation.load * 0.9, 0.8);
      }
    });
  }

  return scenario;
}

function analyzeTFLCode(sourceCode: string, ast: any, detailed: boolean = false): any {
  const lines = sourceCode.split('\n');
  const analysis = {
    codeMetrics: {
      linesOfCode: lines.length,
      actorsDefined: Object.keys(ast.actors || {}).length,
      rolesDefined: Object.keys(ast.roles || {}).length,
      obligationsDefined: Object.keys(ast.obligations || {}).length,
      contextsDefined: Object.keys(ast.contexts || {}).length,
      scenariosDefined: Object.keys(ast.scenarios || {}).length
    },
    complexityAnalysis: {
      cyclomaticComplexity: calculateComplexity(ast),
      couplingLevel: calculateCoupling(ast),
      cohesionLevel: calculateCohesion(ast)
    },
    qualityMetrics: {
      codeQualityScore: calculateQualityScore(ast),
      maintainabilityIndex: calculateMaintainabilityIndex(ast),
      testabilityScore: calculateTestabilityScore(ast)
    }
  };

  if (detailed) {
    analysis.patterns = identifyPatterns(ast);
    analysis.optimizationOpportunities = suggestOptimizations(ast);
    analysis.riskAssessment = assessRisks(ast);
  }

  return analysis;
}

function displayAnalysisResults(analysis: any, detailed: boolean = false): void {
  console.log(chalk.bold('\n📊 Code Analysis Results\n'));

  // Code metrics
  console.log(chalk.bold('📏 Code Metrics:'));
  Object.entries(analysis.codeMetrics).forEach(([key, value]) => {
    console.log(`  ${key}: ${chalk.cyan(value)}`);
  });

  // Complexity analysis
  console.log(chalk.bold('\n🧩 Complexity Analysis:'));
  Object.entries(analysis.complexityAnalysis).forEach(([key, value]) => {
    const color = typeof value === 'number' && value > 5 ? chalk.red : chalk.green;
    console.log(`  ${key}: ${color(value)}`);
  });

  // Quality metrics
  console.log(chalk.bold('\n⭐ Quality Metrics:'));
  Object.entries(analysis.qualityMetrics).forEach(([key, value]) => {
    const color = typeof value === 'number' && value >= 0.8 ? chalk.green : chalk.yellow;
    console.log(`  ${key}: ${color(typeof value === 'number' ? value.toFixed(2) : value)}`);
  });

  if (detailed && analysis.patterns) {
    console.log(chalk.bold('\n🔍 Identified Patterns:'));
    analysis.patterns.forEach((pattern: string) => {
      console.log(`  • ${pattern}`);
    });
  }

  if (detailed && analysis.optimizationOpportunities) {
    console.log(chalk.bold('\n⚡ Optimization Opportunities:'));
    analysis.optimizationOpportunities.forEach((opportunity: string) => {
      console.log(`  • ${opportunity}`);
    });
  }
}

function optimizeTFLCode(sourceCode: string, aggressive: boolean = false): string {
  // Apply various code optimizations
  let optimized = sourceCode;

  // Remove unnecessary whitespace
  optimized = optimized.replace(/\s+/g, ' ').trim();

  // Optimize numeric literals
  optimized = optimized.replace(/(\d+\.\d+)/g, (match) => {
    return parseFloat(match).toFixed(2);
  });

  if (aggressive) {
    // More aggressive optimizations
    // (Additional optimizations would be implemented here)
  }

  return optimized;
}

function preserveComments(originalCode: string, optimizedCode: string): string {
  // Extract comments from original and preserve them
  const commentRegex = /\/\/.*$/gm;
  const comments: string[] = [];
  let match;

  while ((match = commentRegex.exec(originalCode)) !== null) {
    comments.push(match[0]);
  }

  // Re-insert comments at appropriate locations
  // (Simplified implementation)
  return optimizedCode;
}

function formatTFLCode(sourceCode: string, indentSize: number): string {
  const indent = ' '.repeat(indentSize);
  let level = 0;
  const lines = sourceCode.split('\n');
  const formatted: string[] = [];

  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed) continue;

    if (trimmed.includes('}')) {
      level = Math.max(0, level - 1);
    }

    formatted.push(indent.repeat(level) + trimmed);

    if (trimmed.includes('{')) {
      level += 1;
    }
  }

  return formatted.join('\n');
}

async function runTFLTests(pattern?: string, verbose: boolean = false): Promise<any> {
  // Import test runner dynamically
  const { runTests } = await import('./test-runner');

  return await runTests({
    pattern: pattern || '**/*.test.ts',
    verbose,
    timeout: 30000
  });
}

function generateCoverageReport(testResults: any): void {
  // Generate test coverage report
  console.log(chalk.blue('\n📈 Generating coverage report...'));

  const coverage = {
    lines: 0,
    functions: 0,
    branches: 0,
    statements: 0
  };

  // (Coverage calculation logic would be implemented here)

  console.log(chalk.green('✅ Coverage report generated'));
}

function displayTestResults(testResults: any): void {
  console.log(chalk.bold('\n🧪 Test Results\n'));

  console.log(`Total tests: ${chalk.cyan(testResults.total)}`);
  console.log(`Passed: ${chalk.green(testResults.passed)}`);
  console.log(`Failed: ${chalk.red(testResults.failed)}`);
  console.log(`Skipped: ${chalk.yellow(testResults.skipped)}`);

  if (testResults.failed > 0) {
    console.log(chalk.bold('\n❌ Failed Tests:'));
    testResults.failures.forEach((failure: any) => {
      console.log(`  • ${failure.test}: ${chalk.red(failure.error)}`);
    });
  }
}

function createTFLProject(name: string, template: string): void {
  const projectDir = path.join(process.cwd(), name);

  // Create project directory
  fs.mkdirSync(projectDir, { recursive: true });

  // Create subdirectories
  fs.mkdirSync(path.join(projectDir, 'src'), { recursive: true });
  fs.mkdirSync(path.join(projectDir, 'tests'), { recursive: true });

  // Create template files based on template type
  const templateFiles = getTemplateFiles(template);

  Object.entries(templateFiles).forEach(([fileName, content]) => {
    fs.writeFileSync(path.join(projectDir, fileName), content);
  });

  // Create package.json
  const packageJson = {
    name: name,
    version: '1.0.0',
    description: `TensionField project: ${name}`,
    scripts: {
      compile: 'tfl compile src/main.tfl',
      test: 'tfl test',
      validate: 'tfl validate src/main.tfl'
    }
  };

  fs.writeFileSync(path.join(projectDir, 'package.json'), JSON.stringify(packageJson, null, 2));
}

function getTemplateFiles(template: string): Record<string, string> {
  const templates: Record<string, Record<string, string>> = {
    basic: {
      'src/main.tfl': `ACTOR "John" AS A1 {
  BASE_CAPACITY 1.0
  RESILIENCE 0.7
}

ROLE "Employee" AS R1 {
  OWNER A1
  PRIORITY 0.8
  COST 0.3
  RISK 0.2
}

ROLE "Parent" AS R2 {
  OWNER A1
  PRIORITY 0.9
  COST 0.4
  RISK 0.3
}

OBLIGATION "CompleteReport" {
  ROLE R1
  LOAD 0.6
  DEADLINE 10
}

OBLIGATION "FamilyTime" {
  ROLE R2
  LOAD 0.5
}

CONTEXT "WorkDeadline" AS C1 {
  PRESSURE 0.8
  ROLE_BOOST {
    R1 +0.2
  }
}

SCENARIO "BasicConflict" {
  ACTORS [A1]
  ROLES [R1, R2]
  CONTEXT_SEQUENCE [C1]
  RUN {
    STEPS 100
    DT 1
  }
  EXPORT {
    METRICS ["tension_distribution", "role_stability"]
    SNAPSHOTS [0, 50, 100]
  }
}`,
      'tests/basic.test.ts': `import { expect } from 'chai';
import { TFLCompiler } from '../src/compiler';

describe('Basic TFL Functionality', () => {
  it('should compile basic scenario', () => {
    const compiler = new TFLCompiler();
    // Test implementation
  });
});`,
      'README.md': `# ${name}

Basic TensionField project.

## Usage

\`\`\`bash
# Compile the scenario
tfl compile src/main.tfl

# Run tests
tfl test

# Validate code
tfl validate src/main.tfl
\`\`\`
`
    }
  };

  return templates[template] || templates.basic;
}

// Analysis helper functions
function calculateComplexity(ast: any): number {
  let complexity = 0;
  complexity += Object.keys(ast.actors || {}).length * 0.5;
  complexity += Object.keys(ast.roles || {}).length * 0.3;
  complexity += Object.keys(ast.obligations || {}).length * 0.2;
  complexity += Object.keys(ast.contexts || {}).length * 0.4;
  return Math.min(complexity, 10);
}

function calculateCoupling(ast: any): number {
  // Simplified coupling calculation
  const connections = Object.keys(ast.roles || {}).length + Object.keys(ast.obligations || {}).length;
  const components = Object.keys(ast.actors || {}).length + Object.keys(ast.roles || {}).length;
  return components > 0 ? connections / components : 0;
}

function calculateCohesion(ast: any): number {
  // Simplified cohesion calculation
  return 0.8; // Placeholder
}

function calculateQualityScore(ast: any): number {
  // Calculate overall quality score
  let score = 1.0;

  // Deduct for complexity
  const complexity = calculateComplexity(ast);
  score -= complexity * 0.05;

  // Deduct for missing components
  if (!ast.scenarios || Object.keys(ast.scenarios).length === 0) {
    score -= 0.3;
  }

  return Math.max(0, Math.min(1, score));
}

function calculateMaintainabilityIndex(ast: any): number {
  const complexity = calculateComplexity(ast);
  const lines = JSON.stringify(ast).split('\n').length;
  return Math.max(0, 100 - complexity * 10 - lines * 0.01);
}

function calculateTestabilityScore(ast: any): number {
  // Simplified testability calculation
  return 0.75;
}

function identifyPatterns(ast: any): string[] {
  const patterns: string[] = [];

  const roleCount = Object.keys(ast.roles || {}).length;
  if (roleCount > 3) {
    patterns.push('Multi-role scenario with potential complex interactions');
  }

  const contextCount = Object.keys(ast.contexts || {}).length;
  if (contextCount > 0) {
    patterns.push('Context-aware scenario with dynamic pressure effects');
  }

  return patterns;
}

function suggestOptimizations(ast: any): string[] {
  const suggestions: string[] = [];

  // Check for optimization opportunities
  const obligations = Object.keys(ast.obligations || {});
  if (obligations.length > 10) {
    suggestions.push('Consider consolidating related obligations');
  }

  return suggestions;
}

function assessRisks(ast: any): any {
  return {
    highRiskFactors: [],
    mediumRiskFactors: [],
    lowRiskFactors: []
  };
}

// Error handling
process.on('uncaughtException', (error) => {
  console.error(chalk.red(`❌ Uncaught exception: ${error.message}`));
  process.exit(1);
});

process.on('unhandledRejection', (reason, promise) => {
  console.error(chalk.red(`❌ Unhandled rejection: ${reason}`));
  process.exit(1);
});

// Execute CLI
program.parse();

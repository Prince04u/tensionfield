"""
TensionField TFL Service

Advanced Tension Field Language service providing DSL compilation,
validation, execution, and management capabilities.

Target: Complete TFL DSL processing and simulation integration.
"""

from typing import Dict, List, Optional, Set, Tuple, Any, Union
import logging
from datetime import datetime
from collections import defaultdict
import uuid
import json
import re

from ..schemas import TFLCompileRequest, TFLCompileResponse
from ..db import get_db
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class TFLService:
    """
    Comprehensive TFL (Tension Field Language) service handling:

    - TFL code compilation and validation
    - AST generation and optimization
    - Scenario execution from TFL
    - TFL code analysis and optimization
    - Multi-scenario TFL orchestration
    """

    def __init__(self):
        self.compiled_scenarios = {}  # scenario_id -> compiled_scenario
        self.tfl_cache = {}  # code_hash -> compiled_result
        self.validation_cache = {}  # code_hash -> validation_result
        self.optimization_cache = {}  # code_hash -> optimized_code

        # TFL language components
        self.keywords = {
            'ACTOR', 'ROLE', 'CONTEXT', 'OBLIGATION', 'SCENARIO',
            'AS', 'OWNER', 'PRIORITY', 'COST', 'LOAD', 'DEADLINE',
            'PRESSURE', 'ROLE_BOOST', 'RUN', 'STEPS', 'DT', 'EXPORT',
            'METRICS', 'SNAPSHOTS', 'FROM', 'TO'
        }

        self.performance_metrics = {
            "compilations_performed": 0,
            "validations_completed": 0,
            "executions_run": 0,
            "optimizations_applied": 0,
            "errors_encountered": 0,
            "cache_hits": 0,
            "code_lines_processed": 0
        }

    def compile_tfl(self, compile_request: TFLCompileRequest) -> TFLCompileResponse:
        """
        Compile TFL code into executable scenario.

        Args:
            compile_request: TFL compilation request

        Returns:
            Compilation response
        """
        self.performance_metrics["compilations_performed"] += 1

        tfl_code = compile_request.tfl_code
        code_hash = self._calculate_code_hash(tfl_code)

        # Check cache first
        if code_hash in self.tfl_cache:
            self.performance_metrics["cache_hits"] += 1
            cached_result = self.tfl_cache[code_hash]
            return TFLCompileResponse(
                success=cached_result['success'],
                scenario_id=cached_result.get('scenario_id'),
                compiled_scenario=cached_result.get('compiled_scenario'),
                errors=cached_result.get('errors', []),
                warnings=cached_result.get('warnings', []),
                metadata=cached_result.get('metadata', {})
            )

        # Parse and validate TFL code
        try:
            # Tokenize
            tokens = self._tokenize_tfl(tfl_code)
            self.performance_metrics["code_lines_processed"] += len(tfl_code.split('\n'))

            # Parse into AST
            ast = self._parse_tfl(tokens)

            # Validate AST
            validation_result = self._validate_ast(ast)

            if not validation_result['valid']:
                return TFLCompileResponse(
                    success=False,
                    errors=validation_result['errors'],
                    warnings=validation_result['warnings']
                )

            # Compile to executable scenario
            compiled_scenario = self._compile_ast_to_scenario(ast)

            # Optimize if requested
            if compile_request.optimize:
                compiled_scenario = self._optimize_compiled_scenario(compiled_scenario)

            # Generate scenario ID
            scenario_id = str(uuid.uuid4())

            # Store compiled scenario
            self.compiled_scenarios[scenario_id] = {
                'scenario_id': scenario_id,
                'compiled_scenario': compiled_scenario,
                'original_code': tfl_code,
                'created_at': datetime.utcnow(),
                'metadata': {
                    'code_hash': code_hash,
                    'lines_of_code': len(tfl_code.split('\n')),
                    'complexity_score': self._calculate_complexity_score(ast),
                    'optimization_applied': compile_request.optimize
                }
            }

            # Cache result
            cache_entry = {
                'success': True,
                'scenario_id': scenario_id,
                'compiled_scenario': compiled_scenario,
                'errors': [],
                'warnings': validation_result['warnings'],
                'metadata': self.compiled_scenarios[scenario_id]['metadata']
            }
            self.tfl_cache[code_hash] = cache_entry

            return TFLCompileResponse(
                success=True,
                scenario_id=scenario_id,
                compiled_scenario=compiled_scenario,
                warnings=validation_result['warnings'],
                metadata=self.compiled_scenarios[scenario_id]['metadata']
            )

        except Exception as e:
            logger.error(f"TFL compilation error: {e}")
            self.performance_metrics["errors_encountered"] += 1

            return TFLCompileResponse(
                success=False,
                errors=[f"Compilation failed: {str(e)}"]
            )

    def validate_tfl(self, tfl_code: str) -> Dict[str, Any]:
        """
        Validate TFL code without full compilation.

        Args:
            tfl_code: TFL code to validate

        Returns:
            Validation result
        """
        self.performance_metrics["validations_completed"] += 1

        code_hash = self._calculate_code_hash(tfl_code)

        # Check cache
        if code_hash in self.validation_cache:
            return self.validation_cache[code_hash]

        try:
            # Tokenize and parse
            tokens = self._tokenize_tfl(tfl_code)
            ast = self._parse_tfl(tokens)

            # Validate
            validation_result = self._validate_ast(ast)

            # Cache result
            self.validation_cache[code_hash] = validation_result

            return validation_result

        except Exception as e:
            validation_result = {
                'valid': False,
                'errors': [f"Validation failed: {str(e)}"],
                'warnings': []
            }

            self.validation_cache[code_hash] = validation_result
            return validation_result

    def execute_tfl_scenario(self, scenario_id: str, execution_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute a compiled TFL scenario.

        Args:
            scenario_id: ID of compiled scenario
            execution_params: Execution parameters

        Returns:
            Execution result
        """
        self.performance_metrics["executions_run"] += 1

        if scenario_id not in self.compiled_scenarios:
            return {'error': 'Compiled scenario not found'}

        compiled_data = self.compiled_scenarios[scenario_id]
        scenario_config = compiled_data['compiled_scenario']

        # Merge execution parameters
        if execution_params:
            scenario_config.update(execution_params)

        # This would integrate with simulation service
        # For now, return the scenario configuration
        execution_result = {
            'scenario_id': scenario_id,
            'execution_started': datetime.utcnow(),
            'scenario_config': scenario_config,
            'status': 'prepared_for_execution'
        }

        return execution_result

    def optimize_tfl_code(self, tfl_code: str) -> Dict[str, Any]:
        """
        Optimize TFL code for better performance.

        Args:
            tfl_code: TFL code to optimize

        Returns:
            Optimization result
        """
        self.performance_metrics["optimizations_applied"] += 1

        code_hash = self._calculate_code_hash(tfl_code)

        # Check cache
        if code_hash in self.optimization_cache:
            return self.optimization_cache[code_hash]

        try:
            # Parse code
            tokens = self._tokenize_tfl(tfl_code)
            ast = self._parse_tfl(tokens)

            # Apply optimizations
            optimized_ast = self._optimize_ast(ast)
            optimized_code = self._ast_to_tfl(optimized_ast)

            optimization_result = {
                'original_code': tfl_code,
                'optimized_code': optimized_code,
                'optimizations_applied': self._get_applied_optimizations(ast, optimized_ast),
                'performance_improvement': self._estimate_performance_improvement(ast, optimized_ast),
                'code_hash': code_hash
            }

            # Cache result
            self.optimization_cache[code_hash] = optimization_result

            return optimization_result

        except Exception as e:
            return {
                'error': f"Optimization failed: {str(e)}",
                'original_code': tfl_code
            }

    def analyze_tfl_code(self, tfl_code: str) -> Dict[str, Any]:
        """
        Analyze TFL code for insights and metrics.

        Args:
            tfl_code: TFL code to analyze

        Returns:
            Code analysis result
        """
        try:
            tokens = self._tokenize_tfl(tfl_code)
            ast = self._parse_tfl(tokens)

            analysis = {
                'code_metrics': self._calculate_code_metrics(tfl_code, ast),
                'complexity_analysis': self._analyze_code_complexity(ast),
                'pattern_recognition': self._recognize_code_patterns(ast),
                'optimization_suggestions': self._suggest_optimizations(ast),
                'quality_score': self._calculate_code_quality_score(ast)
            }

            return analysis

        except Exception as e:
            return {
                'error': f"Analysis failed: {str(e)}",
                'code_metrics': {'lines': len(tfl_code.split('\n'))}
            }

    def _tokenize_tfl(self, tfl_code: str) -> List[Tuple[str, str]]:
        """
        Tokenize TFL code into tokens.

        Args:
            tfl_code: TFL code to tokenize

        Returns:
            List of (token_type, token_value) tuples
        """
        tokens = []
        lines = tfl_code.strip().split('\n')

        for line in lines:
            line = line.strip()
            if not line or line.startswith('//'):
                continue

            # Split by whitespace and special characters
            parts = re.findall(r'\w+|[{}(),.=<>"]+', line)

            for part in parts:
                if part in self.keywords:
                    tokens.append(('KEYWORD', part))
                elif re.match(r'^\d+(\.\d+)?$', part):
                    tokens.append(('NUMBER', part))
                elif re.match(r'^".*"$', part):
                    tokens.append(('STRING', part))
                elif part in '(){},.=':
                    tokens.append(('PUNCTUATION', part))
                elif re.match(r'^[A-Z_][A-Z0-9_]*$', part):
                    tokens.append(('IDENTIFIER', part))
                else:
                    tokens.append(('IDENTIFIER', part))

        return tokens

    def _parse_tfl(self, tokens: List[Tuple[str, str]]) -> Dict[str, Any]:
        """
        Parse tokens into AST.

        Args:
            tokens: Token list

        Returns:
            AST dictionary
        """
        ast = {
            'actors': {},
            'roles': {},
            'contexts': {},
            'obligations': {},
            'scenarios': {}
        }

        i = 0
        while i < len(tokens):
            token_type, token_value = tokens[i]

            if token_type == 'KEYWORD':
                if token_value == 'ACTOR':
                    actor_ast = self._parse_actor(tokens, i)
                    ast['actors'][actor_ast['id']] = actor_ast
                    i = actor_ast['end_index']
                elif token_value == 'ROLE':
                    role_ast = self._parse_role(tokens, i)
                    ast['roles'][role_ast['id']] = role_ast
                    i = role_ast['end_index']
                elif token_value == 'CONTEXT':
                    context_ast = self._parse_context(tokens, i)
                    ast['contexts'][context_ast['id']] = context_ast
                    i = context_ast['end_index']
                elif token_value == 'OBLIGATION':
                    obligation_ast = self._parse_obligation(tokens, i)
                    ast['obligations'][obligation_ast['id']] = obligation_ast
                    i = obligation_ast['end_index']
                elif token_value == 'SCENARIO':
                    scenario_ast = self._parse_scenario(tokens, i)
                    ast['scenarios'][scenario_ast['id']] = scenario_ast
                    i = scenario_ast['end_index']
                else:
                    i += 1
            else:
                i += 1

        return ast

    def _parse_actor(self, tokens: List[Tuple[str, str]], start_index: int) -> Dict[str, Any]:
        """Parse ACTOR declaration."""
        actor = {'type': 'actor', 'properties': {}}

        i = start_index + 1  # Skip 'ACTOR'

        # Parse actor name
        if i < len(tokens) and tokens[i][0] == 'STRING':
            actor['name'] = tokens[i][1].strip('"')
            i += 1

        # Parse 'AS' keyword
        if i < len(tokens) and tokens[i][1] == 'AS':
            i += 1

        # Parse actor ID
        if i < len(tokens) and tokens[i][0] == 'IDENTIFIER':
            actor['id'] = tokens[i][1]
            i += 1

        # Parse properties
        if i < len(tokens) and tokens[i][1] == '{':
            i += 1
            while i < len(tokens) and tokens[i][1] != '}':
                if tokens[i][0] == 'IDENTIFIER':
                    prop_name = tokens[i][1]
                    i += 1
                    if i < len(tokens) and tokens[i][1] == '=':
                        i += 1
                        if i < len(tokens):
                            prop_value = tokens[i][1]
                            if tokens[i][0] == 'NUMBER':
                                prop_value = float(prop_value)
                            actor['properties'][prop_name.lower()] = prop_value
                            i += 1
                else:
                    i += 1

            if i < len(tokens) and tokens[i][1] == '}':
                i += 1

        actor['end_index'] = i
        return actor

    def _parse_role(self, tokens: List[Tuple[str, str]], start_index: int) -> Dict[str, Any]:
        """Parse ROLE declaration."""
        role = {'type': 'role', 'properties': {}}

        i = start_index + 1  # Skip 'ROLE'

        # Parse role name
        if i < len(tokens) and tokens[i][0] == 'STRING':
            role['name'] = tokens[i][1].strip('"')
            i += 1

        # Parse 'AS' keyword
        if i < len(tokens) and tokens[i][1] == 'AS':
            i += 1

        # Parse role ID
        if i < len(tokens) and tokens[i][0] == 'IDENTIFIER':
            role['id'] = tokens[i][1]
            i += 1

        # Parse properties
        if i < len(tokens) and tokens[i][1] == '{':
            i += 1
            while i < len(tokens) and tokens[i][1] != '}':
                if tokens[i][0] == 'IDENTIFIER':
                    prop_name = tokens[i][1]
                    i += 1
                    if i < len(tokens) and tokens[i][1] == '=':
                        i += 1
                        if i < len(tokens):
                            prop_value = tokens[i][1]
                            if tokens[i][0] == 'NUMBER':
                                prop_value = float(prop_value)
                            role['properties'][prop_name.lower()] = prop_value
                            i += 1
                else:
                    i += 1

            if i < len(tokens) and tokens[i][1] == '}':
                i += 1

        role['end_index'] = i
        return role

    def _parse_context(self, tokens: List[Tuple[str, str]], start_index: int) -> Dict[str, Any]:
        """Parse CONTEXT declaration."""
        context = {'type': 'context', 'properties': {}}

        i = start_index + 1  # Skip 'CONTEXT'

        # Parse context name
        if i < len(tokens) and tokens[i][0] == 'STRING':
            context['name'] = tokens[i][1].strip('"')
            i += 1

        # Parse 'AS' keyword
        if i < len(tokens) and tokens[i][1] == 'AS':
            i += 1

        # Parse context ID
        if i < len(tokens) and tokens[i][0] == 'IDENTIFIER':
            context['id'] = tokens[i][1]
            i += 1

        # Parse properties and boosts
        if i < len(tokens) and tokens[i][1] == '{':
            i += 1
            while i < len(tokens) and tokens[i][1] != '}':
                if tokens[i][1] == 'PRESSURE':
                    i += 1
                    if i < len(tokens) and tokens[i][1] == '=':
                        i += 1
                        if i < len(tokens) and tokens[i][0] == 'NUMBER':
                            context['properties']['pressure'] = float(tokens[i][1])
                            i += 1
                elif tokens[i][1] == 'ROLE_BOOST':
                    i += 1
                    if i < len(tokens) and tokens[i][1] == '{':
                        boosts = {}
                        i += 1
                        while i < len(tokens) and tokens[i][1] != '}':
                            if tokens[i][0] == 'IDENTIFIER':
                                role_id = tokens[i][1]
                                i += 1
                                if i < len(tokens) and tokens[i][1] == '+':
                                    i += 1
                                    if i < len(tokens) and tokens[i][0] == 'NUMBER':
                                        boost_value = float(tokens[i][1])
                                        boosts[role_id] = boost_value
                                        i += 1
                            else:
                                i += 1
                        context['role_boosts'] = boosts
                        if i < len(tokens) and tokens[i][1] == '}':
                            i += 1
                else:
                    i += 1

            if i < len(tokens) and tokens[i][1] == '}':
                i += 1

        context['end_index'] = i
        return context

    def _parse_obligation(self, tokens: List[Tuple[str, str]], start_index: int) -> Dict[str, Any]:
        """Parse OBLIGATION declaration."""
        obligation = {'type': 'obligation', 'properties': {}}

        i = start_index + 1  # Skip 'OBLIGATION'

        # Parse obligation name
        if i < len(tokens) and tokens[i][0] == 'STRING':
            obligation['name'] = tokens[i][1].strip('"')
            i += 1

        # Parse properties
        if i < len(tokens) and tokens[i][1] == '{':
            i += 1
            while i < len(tokens) and tokens[i][1] != '}':
                if tokens[i][1] == 'ROLE':
                    i += 1
                    if i < len(tokens) and tokens[i][0] == 'IDENTIFIER':
                        obligation['role'] = tokens[i][1]
                        i += 1
                elif tokens[i][1] == 'LOAD':
                    i += 1
                    if i < len(tokens) and tokens[i][1] == '=':
                        i += 1
                        if i < len(tokens) and tokens[i][0] == 'NUMBER':
                            obligation['properties']['load'] = float(tokens[i][1])
                            i += 1
                elif tokens[i][1] == 'DEADLINE':
                    i += 1
                    if i < len(tokens) and tokens[i][1] == '=':
                        i += 1
                        if i < len(tokens) and tokens[i][0] == 'NUMBER':
                            obligation['properties']['deadline'] = int(tokens[i][1])
                            i += 1
                else:
                    i += 1

            if i < len(tokens) and tokens[i][1] == '}':
                i += 1

        # Generate ID from name if not specified
        if 'id' not in obligation:
            obligation['id'] = f"obl_{hash(obligation.get('name', str(uuid.uuid4()))) % 1000}"

        obligation['end_index'] = i
        return obligation

    def _parse_scenario(self, tokens: List[Tuple[str, str]], start_index: int) -> Dict[str, Any]:
        """Parse SCENARIO declaration."""
        scenario = {'type': 'scenario', 'properties': {}}

        i = start_index + 1  # Skip 'SCENARIO'

        # Parse scenario name
        if i < len(tokens) and tokens[i][0] == 'STRING':
            scenario['name'] = tokens[i][1].strip('"')
            i += 1

        # Parse properties
        if i < len(tokens) and tokens[i][1] == '{':
            i += 1
            while i < len(tokens) and tokens[i][1] != '}':
                if tokens[i][1] == 'ACTORS':
                    i += 1
                    if i < len(tokens) and tokens[i][1] == '[':
                        actors = []
                        i += 1
                        while i < len(tokens) and tokens[i][1] != ']':
                            if tokens[i][0] == 'IDENTIFIER':
                                actors.append(tokens[i][1])
                            i += 1
                        scenario['actors'] = actors
                        if i < len(tokens) and tokens[i][1] == ']':
                            i += 1
                elif tokens[i][1] == 'ROLES':
                    i += 1
                    if i < len(tokens) and tokens[i][1] == '[':
                        roles = []
                        i += 1
                        while i < len(tokens) and tokens[i][1] != ']':
                            if tokens[i][0] == 'IDENTIFIER':
                                roles.append(tokens[i][1])
                            i += 1
                        scenario['roles'] = roles
                        if i < len(tokens) and tokens[i][1] == ']':
                            i += 1
                elif tokens[i][1] == 'CONTEXT_SEQUENCE':
                    i += 1
                    if i < len(tokens) and tokens[i][1] == '[':
                        contexts = []
                        i += 1
                        while i < len(tokens) and tokens[i][1] != ']':
                            if tokens[i][0] == 'IDENTIFIER':
                                contexts.append(tokens[i][1])
                            i += 1
                        scenario['context_sequence'] = contexts
                        if i < len(tokens) and tokens[i][1] == ']':
                            i += 1
                elif tokens[i][1] == 'RUN':
                    run_config = {}
                    i += 1
                    if i < len(tokens) and tokens[i][1] == '{':
                        i += 1
                        while i < len(tokens) and tokens[i][1] != '}':
                            if tokens[i][1] == 'STEPS':
                                i += 1
                                if i < len(tokens) and tokens[i][1] == '=':
                                    i += 1
                                    if i < len(tokens) and tokens[i][0] == 'NUMBER':
                                        run_config['steps'] = int(tokens[i][1])
                                        i += 1
                            elif tokens[i][1] == 'DT':
                                i += 1
                                if i < len(tokens) and tokens[i][1] == '=':
                                    i += 1
                                    if i < len(tokens) and tokens[i][0] == 'NUMBER':
                                        run_config['dt'] = float(tokens[i][1])
                                        i += 1
                            else:
                                i += 1
                        if i < len(tokens) and tokens[i][1] == '}':
                            i += 1
                    scenario['run_config'] = run_config
                elif tokens[i][1] == 'EXPORT':
                    export_config = {}
                    i += 1
                    if i < len(tokens) and tokens[i][1] == '{':
                        i += 1
                        while i < len(tokens) and tokens[i][1] != '}':
                            if tokens[i][1] == 'METRICS':
                                i += 1
                                if i < len(tokens) and tokens[i][1] == '[':
                                    metrics = []
                                    i += 1
                                    while i < len(tokens) and tokens[i][1] != ']':
                                        if tokens[i][0] == 'STRING':
                                            metrics.append(tokens[i][1].strip('"'))
                                        i += 1
                                    export_config['metrics'] = metrics
                                    if i < len(tokens) and tokens[i][1] == ']':
                                        i += 1
                            elif tokens[i][1] == 'SNAPSHOTS':
                                i += 1
                                if i < len(tokens) and tokens[i][1] == '[':
                                    snapshots = []
                                    i += 1
                                    while i < len(tokens) and tokens[i][1] != ']':
                                        if tokens[i][0] == 'NUMBER':
                                            snapshots.append(int(tokens[i][1]))
                                        i += 1
                                    export_config['snapshots'] = snapshots
                                    if i < len(tokens) and tokens[i][1] == ']':
                                        i += 1
                            else:
                                i += 1
                        if i < len(tokens) and tokens[i][1] == '}':
                            i += 1
                    scenario['export_config'] = export_config
                else:
                    i += 1

            if i < len(tokens) and tokens[i][1] == '}':
                i += 1

        # Generate ID from name if not specified
        if 'id' not in scenario:
            scenario['id'] = f"scenario_{hash(scenario.get('name', str(uuid.uuid4()))) % 1000}"

        scenario['end_index'] = i
        return scenario

    def _validate_ast(self, ast: Dict[str, Any]) -> Dict[str, Any]:
        """Validate AST for correctness."""
        validation_result = {
            'valid': True,
            'errors': [],
            'warnings': []
        }

        # Validate actors
        actor_ids = set(ast['actors'].keys())
        if not actor_ids:
            validation_result['errors'].append("No actors defined in TFL code")
            validation_result['valid'] = False

        # Validate roles
        role_ids = set(ast['roles'].keys())
        for role_id, role in ast['roles'].items():
            if role.get('properties', {}).get('owner') not in actor_ids:
                validation_result['errors'].append(f"Role {role_id} references unknown actor")
                validation_result['valid'] = False

        # Validate obligations
        for obl_id, obligation in ast['obligations'].items():
            assigned_role = obligation.get('role')
            if assigned_role and assigned_role not in role_ids:
                validation_result['errors'].append(f"Obligation {obl_id} references unknown role {assigned_role}")
                validation_result['valid'] = False

        # Validate scenarios
        for scenario_id, scenario in ast['scenarios'].items():
            # Check actors exist
            scenario_actors = scenario.get('actors', [])
            for actor in scenario_actors:
                if actor not in actor_ids:
                    validation_result['errors'].append(f"Scenario {scenario_id} references unknown actor {actor}")
                    validation_result['valid'] = False

            # Check roles exist
            scenario_roles = scenario.get('roles', [])
            for role in scenario_roles:
                if role not in role_ids:
                    validation_result['errors'].append(f"Scenario {scenario_id} references unknown role {role}")
                    validation_result['valid'] = False

        # Warnings for potential issues
        if len(actor_ids) > 10:
            validation_result['warnings'].append("Large number of actors may impact performance")

        if len(ast['obligations']) > 50:
            validation_result['warnings'].append("High number of obligations may create complex interactions")

        return validation_result

    def _compile_ast_to_scenario(self, ast: Dict[str, Any]) -> Dict[str, Any]:
        """Compile AST to executable scenario configuration."""
        # Extract primary scenario (assuming one main scenario)
        primary_scenario = None
        for scenario in ast['scenarios'].values():
            primary_scenario = scenario
            break

        if not primary_scenario:
            raise ValueError("No scenario found in TFL code")

        # Build scenario configuration
        scenario_config = {
            'name': primary_scenario.get('name', 'TFL_Scenario'),
            'actor': {},
            'roles': [],
            'obligations': [],
            'contexts': [],
            'max_steps': primary_scenario.get('run_config', {}).get('steps', 1000),
            'dt': primary_scenario.get('run_config', {}).get('dt', 1.0)
        }

        # Add actors
        for actor_id in primary_scenario.get('actors', []):
            if actor_id in ast['actors']:
                actor_data = ast['actors'][actor_id]
                scenario_config['actor'] = {
                    'name': actor_data['name'],
                    'base_capacity': actor_data['properties'].get('base_capacity', 1.0),
                    'resilience': actor_data['properties'].get('resilience', 0.5)
                }
                break  # Use first actor

        # Add roles
        for role_id in primary_scenario.get('roles', []):
            if role_id in ast['roles']:
                role_data = ast['roles'][role_id]
                role_config = {
                    'name': role_data['name'],
                    'id': role_id,
                    'priority': role_data['properties'].get('priority', 0.5),
                    'cost_factor': role_data['properties'].get('cost', 0.3),
                    'risk_level': role_data['properties'].get('risk', 0.2)
                }
                scenario_config['roles'].append(role_config)

        # Add obligations
        for obl_id, obl_data in ast['obligations'].items():
            obligation_config = {
                'name': obl_data['name'],
                'id': obl_id,
                'load': obl_data['properties'].get('load', 0.5),
                'deadline': obl_data['properties'].get('deadline'),
                'assigned_roles': [obl_data.get('role')] if obl_data.get('role') else []
            }
            scenario_config['obligations'].append(obligation_config)

        # Add contexts
        for context_id in primary_scenario.get('context_sequence', []):
            if context_id in ast['contexts']:
                context_data = ast['contexts'][context_id]
                context_config = {
                    'name': context_data['name'],
                    'id': context_id,
                    'pressure': context_data['properties'].get('pressure', 0.5),
                    'role_boosts': context_data.get('role_boosts', {})
                }
                scenario_config['contexts'].append(context_config)

        return scenario_config

    def _optimize_compiled_scenario(self, scenario_config: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize compiled scenario for better performance."""
        optimized_config = scenario_config.copy()

        # Optimize role priorities
        if 'roles' in optimized_config:
            total_priority = sum(role.get('priority', 0) for role in optimized_config['roles'])
            if total_priority > 1.0:
                # Normalize priorities
                for role in optimized_config['roles']:
                    role['priority'] = role.get('priority', 0) / total_priority

        # Optimize obligation loads
        if 'obligations' in optimized_config:
            for obligation in optimized_config['obligations']:
                load = obligation.get('load', 0.5)
                # Ensure load is reasonable
                obligation['load'] = max(0.1, min(1.0, load))

        return optimized_config

    def _optimize_ast(self, ast: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize AST structure."""
        optimized_ast = ast.copy()

        # Optimize role priorities
        for role in optimized_ast['roles'].values():
            priority = role.get('properties', {}).get('priority', 0.5)
            # Ensure priority is within reasonable bounds
            role['properties']['priority'] = max(0.0, min(1.0, priority))

        # Optimize obligation loads
        for obligation in optimized_ast['obligations'].values():
            load = obligation.get('properties', {}).get('load', 0.5)
            obligation['properties']['load'] = max(0.1, min(1.0, load))

        return optimized_ast

    def _ast_to_tfl(self, ast: Dict[str, Any]) -> str:
        """Convert AST back to TFL code."""
        lines = []

        # Convert actors
        for actor in ast['actors'].values():
            lines.append(f'ACTOR "{actor["name"]}" AS {actor["id"]} {{')
            for prop, value in actor['properties'].items():
                lines.append(f'  {prop.upper()} {value}')
            lines.append('}')

        # Convert roles
        for role in ast['roles'].values():
            lines.append(f'ROLE "{role["name"]}" AS {role["id"]} {{')
            for prop, value in role['properties'].items():
                lines.append(f'  {prop.upper()} {value}')
            lines.append('}')

        # Convert contexts
        for context in ast['contexts'].values():
            lines.append(f'CONTEXT "{context["name"]}" AS {context["id"]} {{')
            if 'properties' in context and 'pressure' in context['properties']:
                lines.append(f'  PRESSURE {context["properties"]["pressure"]}')
            if 'role_boosts' in context:
                lines.append('  ROLE_BOOST {')
                for role_id, boost in context['role_boosts'].items():
                    lines.append(f'    {role_id} +{boost}')
                lines.append('  }')
            lines.append('}')

        # Convert obligations
        for obligation in ast['obligations'].values():
            lines.append(f'OBLIGATION "{obligation["name"]}" {{')
            if 'role' in obligation:
                lines.append(f'  ROLE {obligation["role"]}')
            for prop, value in obligation['properties'].items():
                lines.append(f'  {prop.upper()} {value}')
            lines.append('}')

        # Convert scenarios
        for scenario in ast['scenarios'].values():
            lines.append(f'SCENARIO "{scenario["name"]}" {{')
            if 'actors' in scenario:
                lines.append(f'  ACTORS [{", ".join(scenario["actors"])}]')
            if 'roles' in scenario:
                lines.append(f'  ROLES [{", ".join(scenario["roles"])}]')
            if 'context_sequence' in scenario:
                lines.append(f'  CONTEXT_SEQUENCE [{", ".join(scenario["context_sequence"])}]')
            if 'run_config' in scenario:
                lines.append('  RUN {')
                for key, value in scenario['run_config'].items():
                    lines.append(f'    {key.upper()} {value}')
                lines.append('  }')
            if 'export_config' in scenario:
                lines.append('  EXPORT {')
                if 'metrics' in scenario['export_config']:
                    metrics = scenario['export_config']['metrics']
                    lines.append(f'    METRICS [{", ".join(f'"{m}"' for m in metrics)}]')
                if 'snapshots' in scenario['export_config']:
                    snapshots = scenario['export_config']['snapshots']
                    lines.append(f'    SNAPSHOTS [{", ".join(str(s) for s in snapshots)}]')
                lines.append('  }')
            lines.append('}')

        return '\n'.join(lines)

    def _calculate_code_hash(self, code: str) -> str:
        """Calculate hash of TFL code for caching."""
        import hashlib
        return hashlib.md5(code.strip().encode()).hexdigest()

    def _calculate_complexity_score(self, ast: Dict[str, Any]) -> float:
        """Calculate complexity score of AST."""
        score = 0.0

        score += len(ast['actors']) * 0.5
        score += len(ast['roles']) * 0.3
        score += len(ast['obligations']) * 0.2
        score += len(ast['contexts']) * 0.4
        score += len(ast['scenarios']) * 0.8

        # Add complexity for interconnections
        total_connections = 0
        for role in ast['roles'].values():
            if 'properties' in role and 'owner' in role['properties']:
                total_connections += 1

        for obligation in ast['obligations'].values():
            if 'role' in obligation:
                total_connections += 1

        score += total_connections * 0.1

        return min(score, 10.0)  # Cap at 10

    def _calculate_code_metrics(self, code: str, ast: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate code metrics."""
        lines = code.split('\n')
        return {
            'lines_of_code': len(lines),
            'actors_defined': len(ast['actors']),
            'roles_defined': len(ast['roles']),
            'obligations_defined': len(ast['obligations']),
            'contexts_defined': len(ast['contexts']),
            'scenarios_defined': len(ast['scenarios']),
            'code_density': len(ast['actors']) + len(ast['roles']) + len(ast['obligations']) / max(len(lines), 1)
        }

    def _analyze_code_complexity(self, ast: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze code complexity."""
        return {
            'cyclomatic_complexity': self._calculate_complexity_score(ast),
            'coupling_level': self._calculate_coupling_level(ast),
            'cohesion_level': self._calculate_cohesion_level(ast),
            'maintainability_index': self._calculate_maintainability_index(ast)
        }

    def _recognize_code_patterns(self, ast: Dict[str, Any]) -> List[str]:
        """Recognize common TFL patterns."""
        patterns = []

        # Check for role conflict patterns
        role_count = len(ast['roles'])
        if role_count > 3:
            patterns.append("Multi-role scenario - potential for complex interactions")

        # Check for high-pressure contexts
        high_pressure_contexts = [
            ctx for ctx in ast['contexts'].values()
            if ctx.get('properties', {}).get('pressure', 0) > 0.7
        ]
        if high_pressure_contexts:
            patterns.append("High-pressure contexts detected - may cause rapid tension buildup")

        # Check for deadline-driven obligations
        deadline_obligations = [
            obl for obl in ast['obligations'].values()
            if 'properties' in obl and 'deadline' in obl['properties']
        ]
        if deadline_obligations:
            patterns.append("Deadline-driven obligations - time pressure may affect outcomes")

        return patterns

    def _suggest_optimizations(self, ast: Dict[str, Any]) -> List[str]:
        """Suggest code optimizations."""
        suggestions = []

        # Check for redundant role definitions
        role_names = [role['name'] for role in ast['roles'].values()]
        if len(role_names) != len(set(role_names)):
            suggestions.append("Consider consolidating duplicate role names")

        # Check for unused contexts
        used_contexts = set()
        for scenario in ast['scenarios'].values():
            used_contexts.update(scenario.get('context_sequence', []))

        defined_contexts = set(ast['contexts'].keys())
        unused_contexts = defined_contexts - used_contexts
        if unused_contexts:
            suggestions.append(f"Remove unused contexts: {', '.join(unused_contexts)}")

        # Check for high obligation load
        high_load_obligations = [
            obl_id for obl_id, obl in ast['obligations'].items()
            if obl.get('properties', {}).get('load', 0) > 0.8
        ]
        if high_load_obligations:
            suggestions.append("Consider reducing load on high-load obligations")

        return suggestions

    def _calculate_code_quality_score(self, ast: Dict[str, Any]) -> float:
        """Calculate overall code quality score."""
        score = 1.0

        # Deduct for complexity
        complexity = self._calculate_complexity_score(ast)
        score -= complexity * 0.05

        # Deduct for missing validations
        if not ast['scenarios']:
            score -= 0.3

        # Bonus for good practices
        if len(ast['contexts']) > 0:
            score += 0.1

        return max(0.0, min(1.0, score))

    def _calculate_coupling_level(self, ast: Dict[str, Any]) -> float:
        """Calculate coupling level between components."""
        connections = 0
        total_components = len(ast['actors']) + len(ast['roles']) + len(ast['obligations']) + len(ast['contexts'])

        if total_components == 0:
            return 0.0

        # Count connections
        for role in ast['roles'].values():
            if 'properties' in role and 'owner' in role['properties']:
                connections += 1

        for obligation in ast['obligations'].values():
            if 'role' in obligation:
                connections += 1

        for context in ast['contexts'].values():
            connections += len(context.get('role_boosts', {}))

        return connections / total_components

    def _calculate_cohesion_level(self, ast: Dict[str, Any]) -> float:
        """Calculate cohesion level within components."""
        # Simplified cohesion calculation
        if not ast['scenarios']:
            return 0.0

        scenario = list(ast['scenarios'].values())[0]
        actors_used = len(scenario.get('actors', []))
        roles_used = len(scenario.get('roles', []))
        total_components = len(ast['actors']) + len(ast['roles'])

        if total_components == 0:
            return 0.0

        return (actors_used + roles_used) / total_components

    def _calculate_maintainability_index(self, ast: Dict[str, Any]) -> float:
        """Calculate maintainability index."""
        complexity = self._calculate_complexity_score(ast)
        lines = sum(len(str(component)) for component_type in ast.values()
                   for component in component_type.values())

        # Simplified maintainability calculation
        base_mi = 100.0
        mi = base_mi - (complexity * 10) - (lines * 0.01)

        return max(0.0, min(100.0, mi))

    def _get_applied_optimizations(self, original_ast: Dict[str, Any], optimized_ast: Dict[str, Any]) -> List[str]:
        """Get list of optimizations applied."""
        optimizations = []

        # Check for priority normalization
        original_priorities = []
        optimized_priorities = []

        for role in original_ast['roles'].values():
            original_priorities.append(role.get('properties', {}).get('priority', 0))
        for role in optimized_ast['roles'].values():
            optimized_priorities.append(role.get('properties', {}).get('priority', 0))

        if original_priorities != optimized_priorities:
            optimizations.append("Priority normalization")

        # Check for load optimization
        original_loads = []
        optimized_loads = []

        for obl in original_ast['obligations'].values():
            original_loads.append(obl.get('properties', {}).get('load', 0))
        for obl in optimized_ast['obligations'].values():
            optimized_loads.append(obl.get('properties', {}).get('load', 0))

        if original_loads != optimized_loads:
            optimizations.append("Load optimization")

        return optimizations

    def _estimate_performance_improvement(self, original_ast: Dict[str, Any], optimized_ast: Dict[str, Any]) -> float:
        """Estimate performance improvement from optimizations."""
        # Simplified estimation
        original_complexity = self._calculate_complexity_score(original_ast)
        optimized_complexity = self._calculate_complexity_score(optimized_ast)

        if original_complexity > 0:
            improvement = (original_complexity - optimized_complexity) / original_complexity
            return improvement * 100.0  # Percentage

        return 0.0

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get service performance metrics."""
        return dict(self.performance_metrics)

    def reset_performance_metrics(self):
        """Reset performance metrics counters."""
        for key in self.performance_metrics:
            self.performance_metrics[key] = 0

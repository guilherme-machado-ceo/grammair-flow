"""Identificação do fator comum do Algoritmo PANVIEIRA.

Cópia sem alteração de dois módulos do repositório
guilherme-machado-ceo/semiomorfologia-vieiriana, commit
0d8319aa621ef01f9dbef3ba879c05c3a7232df2. Valem os termos do arquivo LICENSE
desta pasta, não a licença MIT do restante do repositório. Correções devem ser
feitas na origem e copiadas para cá.
"""
from .identificacao import identificar
from .tipos_operadores import IDENTIFICADO, AMBIGUO, Politica

__all__ = ["identificar", "Politica", "IDENTIFICADO", "AMBIGUO"]

import math
from collections.abc import Callable
from main import generate_random_board_unique, print_board
from time import time



class SudokuMRV:
    def __init__(self, grille):
        self.grille = grille
        self.taille = len(grille)
        self.taille_bloc = int(math.sqrt(self.taille))

    def obtenir_valeurs_possibles(self, ligne, col):
        """Retourner les valeurs autorisées pour cette case."""
        if self.grille[ligne][col] != 0:
            return []

        valeurs_interdites = set()

        # 1. Vérifier les valeurs déjà présentes sur la ligne et la colonne.
        for val in self.grille[ligne]: # ligne
            valeurs_interdites.add(val)
        for r in range(self.taille): # col
            valeurs_interdites.add(self.grille[r][col])

        # 2. Repérer le bloc auquel appartient la case, puis vérifier ses valeurs.
        debut_ligne = (ligne // self.taille_bloc) * self.taille_bloc
        debut_col = (col // self.taille_bloc) * self.taille_bloc
        for i in range(self.taille_bloc):
            for j in range(self.taille_bloc):
                valeurs_interdites.add(self.grille[debut_ligne + i][debut_col + j])

        # Le domaine est l'ensemble des chiffres de 1 à N qui ne sont pas interdits
        return [chiffre for chiffre in range(1, self.taille + 1) if chiffre not in valeurs_interdites]

    def mrv_choisir_case(self):
        """Choisir une case vide selon l'heuristique MRV."""

        meilleure_case = None
        min_choix = float('inf')

        for ligne in range(self.taille):
            for col in range(self.taille):
                if self.grille[ligne][col] == 0: # Si la case est vide
                    choix_possibles = self.obtenir_valeurs_possibles(ligne, col)
                    nb_choix = len(choix_possibles)

                    if nb_choix < min_choix:
                        min_choix = nb_choix
                        meilleure_case = (ligne, col, choix_possibles)
                        if nb_choix == 0:
                            return meilleure_case

        return meilleure_case

    def grille_complete_valide(self):
        """Vérifier qu'une grille complète respecte les règles du Sudoku."""
        valeurs_attendues = set(range(1, self.taille + 1))

        if any(set(ligne) != valeurs_attendues for ligne in self.grille):
            return False

        for col in range(self.taille):
            if {self.grille[ligne][col] for ligne in range(self.taille)} != valeurs_attendues:
                return False

        for debut_ligne in range(0, self.taille, self.taille_bloc):
            for debut_col in range(0, self.taille, self.taille_bloc):
                valeurs_bloc = {
                    self.grille[debut_ligne + i][debut_col + j]
                    for i in range(self.taille_bloc)
                    for j in range(self.taille_bloc)
                }
                if valeurs_bloc != valeurs_attendues:
                    return False

        return True

    def resoudre(self, on_step: Callable | None = None, sample_every=1, stats_out=None, _state=None):
        """Résoudre la grille avec le backtracking et l'heuristique MRV."""
        root_call = _state is None
        if root_call:
            _state = {
                "attempts": 0,
                "backtracks": 0,
                "depth": 0,
                "max_depth": 0,
                "last_sent": 0,
                "empty_count": sum(value == 0 for row in self.grille for value in row),
            }
        # Si aucune case vide n'est trouvée, la grille est résolue.
        selection = self.mrv_choisir_case()

        if selection is None:
            solved = self.grille_complete_valide()
            if root_call and stats_out is not None:
                stats_out.update(_state)
            return solved

        ligne, col, choix_possibles = selection

        for chiffre in choix_possibles:
            _state["attempts"] += 1
            self.grille[ligne][col] = chiffre
            _state["depth"] += 1
            _state["max_depth"] = max(_state["max_depth"], _state["depth"])
            if on_step and _state["attempts"] - _state["last_sent"] >= sample_every:
                on_step(
                    self.grille, ligne * 9 + col, _state["attempts"], _state["depth"],
                    _state["backtracks"], _state["max_depth"], _state["empty_count"],
                )
                _state["last_sent"] = _state["attempts"]

            if self.resoudre(on_step, sample_every, stats_out, _state):
                if root_call and stats_out is not None:
                    stats_out.update(_state)
                return True

            self.grille[ligne][col] = 0
            _state["depth"] -= 1
            _state["backtracks"] += 1
            if on_step and _state["attempts"] - _state["last_sent"] >= sample_every:
                on_step(
                    self.grille, ligne * 9 + col, _state["attempts"], _state["depth"],
                    _state["backtracks"], _state["max_depth"], _state["empty_count"],
                )
                _state["last_sent"] = _state["attempts"]

        if root_call and stats_out is not None:
            stats_out.update(_state)
        return False                



if __name__ == "__main__":
    grille_depart = generate_random_board_unique(3)
    print_board(grille_depart)

    dep = time()
    solveur = SudokuMRV(grille_depart)
    solveur.resoudre()
    print("\nGrille résolue :")
    print(f"Temps : {time() - dep:.3f} s")
    print_board(solveur.grille)

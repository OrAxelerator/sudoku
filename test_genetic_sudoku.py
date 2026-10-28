from typing import List
from random import *
from main import print_board, generate_random_board_unique, is_valid
ascii_int = [1, 2, 3, 4, 5, 6, 7, 8, 9]
import time


# fitness = is_valid(remplir(grille, genome)) -> score/81


class ADN:
    def __init__(self, l, grille_depart):
        self.longeur_gene = l
        self.genes = [choice(ascii_int) for _ in range(l)]
        self.fitness = 0
        self.grille_depart = grille_depart

    def __repr__(self):
        return f'genes : {self.genes}, fitness = {self.fitness}'


    def remplir(self, grille): # mettre grille.copy() ?
        index = 0
        for i, line in enumerate(grille):
            for j, el in enumerate(line):
                if el == 0:
                    grille[i][j] = self.genes[index]
                    index += 1

        return grille

    def calcule_fitness(self) -> int:
        grille = [ligne[:] for ligne in self.grille_depart]
        cases_vides = sum(case == 0 for ligne in grille for case in ligne)
        if self.longeur_gene != cases_vides:
            raise ValueError("La longueur des gènes doit correspondre aux cases vides.")

        erreurs = 0
        index_gene = 0
        for ligne in range(9):
            for colonne in range(9):
                if grille[ligne][colonne] == 0:
                    gene = self.genes[index_gene]
                    index_gene += 1
                    if not is_valid(grille, ligne, colonne, gene):
                        erreurs += 1
                    grille[ligne][colonne] = gene

        self.fitness = 1 / (1 + erreurs)
        return erreurs


    def mutation(self, taux):
        for i in range(len(self.genes)):
            if random() < taux:
                self.genes[i] = choice(ascii_int)



class Evolution:
    def __init__(self, target: List[List[int]], pop_taille: int, taux_mutation: int):
        self.target_word: List[List[int]] = [ligne[:] for ligne in target]
        self.longeur: int = sum(case == 0 for ligne in target for case in ligne)
        self.populations: List[ADN] = [ADN(self.longeur, self.target_word) for _ in range(pop_taille)]
        self.taux_mutation: int = taux_mutation

    def __repr__(self):
        string = [p for p in self.populations]
        return string

    def afficher_adn(self):
        for el in self.populations:
            print(el)

    def afficher_grille_sans_erreur(self) -> bool:
        for individu in self.populations:
            if individu.calcule_fitness() == 0:
                grille = individu.remplir([ligne[:] for ligne in self.target_word])
                print("Grille trouvée sans erreur :")
                print_board(grille)
                return True
        return False

    def calc_fitness(self) -> bool:
        for p in self.populations:
            if p.calcule_fitness() == 0:
                return True
        return False

    def single_point_crossover(self, a: ADN, b: ADN) -> ADN: # créer enfant a partir de 2 parents
        if a.longeur_gene != b.longeur_gene:
            raise ValueError("a et b pas la même taille bruh")

        length = a.longeur_gene
        enfant = ADN(length, self.target_word)
        p = randint(1, length - 1)
        enfant.genes = a.genes[0:p] + b.genes[p:]
        
        return enfant


    def duplication(self):
        meilleur = max(self.populations, key=lambda individu: individu.fitness)
        elite = ADN(meilleur.longeur_gene, self.target_word)
        elite.genes = meilleur.genes.copy()
        elite.fitness = meilleur.fitness
        nouvelle_population = [elite]
        poids = [individu.fitness for individu in self.populations]
        if not any(poids):
            raise ValueError("La sélection est impossible : tous les poids sont nuls.")

        while len(nouvelle_population) < len(self.populations):
            parent_a, parent_b = choices(self.populations, weights=poids, k=2)

            enfant = self.single_point_crossover(parent_a, parent_b)
            nouvelle_population.append(enfant)

        self.populations = nouvelle_population

    def muter_pop(self):
        for pop in self.populations[1:]:
            pop.mutation(self.taux_mutation)

    def resoudre(self, max_generations=30000, on_generation=None):
        """Exécute l'évolution existante et signale le meilleur individu de chaque génération."""
        for generation in range(max_generations + 1):
            solved = self.calc_fitness()
            meilleur = max(self.populations, key=lambda individu: individu.fitness)
            if on_generation:
                on_generation(meilleur, generation, solved)
            if solved:
                return True, generation, meilleur
            if generation == max_generations:
                return False, generation, meilleur
            self.duplication()
            self.muter_pop()
    


if __name__ == "__main__":
    TARGET = generate_random_board_unique(difficulty=2)
    print_board(TARGET)

    print("START")

    simulation = Evolution(
        target=TARGET.copy(),
        pop_taille=75,
        taux_mutation=0.01,
    )

    depart = time.time()
    resolu, generation, _ = simulation.resoudre()

    print("--------  fin  -------------")
    if resolu:
        simulation.afficher_grille_sans_erreur()
    else:
        print("Aucune solution trouvée dans la limite de générations.")
    print("boucle : ", generation)
    print(time.time() - depart)

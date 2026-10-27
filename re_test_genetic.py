populations = []
from string import ascii_letters, ascii_lowercase
from typing import List
from random import *
from math import floor

# print(ascii_letters)

TARGET = input("taget : ")


class ADN:
    def __init__(self, l):
        self.longeur_gene = l
        self.genes = [choice(ascii_lowercase) for _ in range(l)]
        self.fitness = 0

    def __repr__(self):
        return f'genes : {self.genes}, fitness = {self.fitness}'

    def calcule_fitness(self):
        score = 0

        if self.longeur_gene != len(TARGET):
            raise ValueError("Bruh target pas de la bonne taille")

        for i in range(self.longeur_gene):
            if self.genes[i] == TARGET[i]:
                score += 1

        self.fitness = score / self.longeur_gene


    def mutation(self, taux):
        for i in range(len(self.genes)):
            if random() < taux:
                self.genes[i] = choice(ascii_lowercase)



class Evolution:
    def __init__(self, target:str, pop_taille:int, taux_mutation: int ):
        self.target_word: str = target
        self.longeur: int = len(target)
        self.populations: List[ADN] = [ADN(self.longeur) for _ in range(pop_taille)]
        self.taux_mutation: int = taux_mutation
        self.pool = []

    def __repr__(self):
        string = [p for p in self.populations]
        return string

    def afficher_adn(self):
        for el in self.populations:
            print(el)

    def calc_fitness(self):
        for p in self.populations:
            p.calcule_fitness()

    def single_point_crossover(self, a: ADN, b: ADN) -> ADN: # créer enfant a partir de 2 parents
        if a.longeur_gene != b.longeur_gene:
            raise ValueError("a et b pas la même taille bruh")

        length = a.longeur_gene
        enfant = ADN(length)
        p = randint(1, length - 1)
        enfant.genes = a.genes[0:p] + b.genes[p:]
        
        return enfant


    def setup_pool(self):
        self.pool = []
        for phrase in self.populations:
            n = floor(phrase.fitness * 100)

            for _ in range(n): # ajoute a quel point elle est correct n fois la phrase
                self.pool.append(phrase)

    def duplication(self):
        if self.pool == []:
            raise ValueError("Pq personne dans self.pool ?")
        
        for i in range(len(self.populations)):
            parent_a = choice(self.pool)
            parent_b = choice(self.pool)

            enfant = self.single_point_crossover(parent_a, parent_b)

            # mutate enfant

            self.populations[i] = enfant # remplace toute la pop

    def muter_pop(self):
        for pop in self.populations:
            pop.mutation(self.taux_mutation)
    

simulation = Evolution(
    target=TARGET,
    pop_taille=50,
    taux_mutation=0.01,
)

i = 0
import time
depart = time.time()
while not any(p.genes == list(TARGET) for p in simulation.populations):
    i += 1
    simulation.calc_fitness()
    simulation.afficher_adn()

    simulation.setup_pool()
    simulation.duplication()
    simulation.muter_pop()
    # print("setup pool et duplqiué")

    simulation.calc_fitness()

print("--------  fin  -------------")
bonne_gene = next(p for p in simulation.populations if p.genes == list(TARGET))
print(f"TARGET : {TARGET}\nGenes : {''.join(bonne_gene.genes)}")
print("bloucle : ", i)
print(time.time() - depart)

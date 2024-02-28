from tokenize import maybe
from CS4412Graph import CS4412Graph, CS4412GraphNode
from abc import ABC, abstractmethod

#Abstract Base Class of PQ_Array and PQ_Heap. 
#Basically an interface to keep function names consistent

class PQ(ABC):

	@abstractmethod
	def __init__(self, network):
		pass
	
	@abstractmethod
	def make_queue(self, network:CS4412Graph):
		'''Adds all nodes to queue.'''
		pass
	
	@abstractmethod
	def insert(self, node:CS4412GraphNode):
		'''Appends new node to end of queue.'''
		pass
	
	@abstractmethod
	def pop_min(self, dist_arr:list[float]):
		'''Given a reference to the distances,
		Pops minimum-value node from queue.'''
		pass

	""" @abstractmethod
	def find_index_by_id(self, node_id:int, arr:list[CS4412GraphNode]):
		'''Returns the index of a given node by searching for it's ID.
		Returns -1 if not found.'''
		pass """ #not necessary in heap?

	@abstractmethod
	def decrease_key(self, node:CS4412GraphNode, dist_arr:list, new_dist:float, prev_arr:list, new_prev:int):
		'''Decreases the dist of node.'''
		pass
		
	@abstractmethod
	def is_empty(self):
		pass
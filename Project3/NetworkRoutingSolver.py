#!/usr/bin/python3


import queue
from CS4412Graph import *
import time
#from PQ_Node import PQ_Node
import math


class NetworkRoutingSolver:
	def __init__( self):
		pass

	def initializeNetwork( self, network ):
		assert( type(network) == CS4412Graph )
		self.network = network

	def getShortestPath( self, destIndex ):
		'''	Input: Destination Index
			Output: A path from self.source to self.dest,
				The total cost of that path,
				In the form {'cost':total_length, 'path':path_edges}. '''
		self.dest_id = destIndex

		path_edges = []
		total_length = self.dists[self.dest_id]
		current_id = self.dest_id

		while self.prevs[current_id] != None:
			#search through previous node's neighbors to find connecting edge
			for e in self.network.nodes[self.prevs[current_id]].neighbors:
				if e.dest == self.network.nodes[current_id]: edge = e
			#make sure we found it
			assert( edge != None)
			#add it to the beginning of path_edges list
			path_edges.insert( 0, (edge.src.loc, edge.dest.loc, '{:.0f}'.format(edge.length)) )
			current_id = self.prevs[current_id]
		
		return {'cost':total_length, 'path':path_edges}


		""" #dummy code begin:
		node = self.network.nodes[self.source]
		edges_left = 3
		while edges_left > 0:
			edge = node.neighbors[2]
			path_edges.append(  )
			total_length += edge.length
			node = edge.dest
			edges_left -= 1
		#dummy code end. """

	def computeShortestPaths( self, srcIndex, use_heap=False ):
		'''Implements Dijkstra's Algorithm. Assumes there may be unreachable Nodes.
		Input:  A Graph of Nodes and Directed Positive Edges. 
				A source node. Directions to use heap or array.
		Output: An array of the shortest paths to each node. '''

		self.source = srcIndex
		t1 = time.time()

		#self.debug()	#debug
		if use_heap:    							#commented out until I build PQ_Heap
			from PQ_Heap import PQ_Heap as PQ
		else:
			from PQ_Array import PQ_Array as PQ

		#BEGIN DIJKSTRA'S ALGORITHM
		self.dists = [math.inf]	* len(self.network.nodes)	#index = node_id 	#holds distances from source
		self.prevs = [None] * len(self.network.nodes)		#index = node_id	#holds previous node_id's
		self.dists[self.source] = 0

		queue = PQ(self.network, self.dists)    #Makes Queue. PQ_Node handles initial dist & prev values
		
		while not queue.is_empty():
			u = queue.pop_min(self.dists)
			for e in u.neighbors:
				v = self.network.nodes[e.dest.node_id]
				if self.dists[u.node_id] + e.length < self.dists[v.node_id]:
					queue.decrease_key(v, self.dists, self.dists[u.node_id] + e.length, self.prevs, u.node_id)	

		#END DIJKSTRA'S ALGORITHM
		
		t2 = time.time()
		return (t2-t1)
	

		
	""" def debug():
		'''this stupid thing is here so I can test shtuff.'''

		#testing  """
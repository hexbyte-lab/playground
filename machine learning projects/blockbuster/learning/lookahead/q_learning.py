import torch
from torch import nn

DISCOUNT = 0.95


def look_ahead(target_network, paid, after, lost):
    with torch.no_grad():
        best_next = target_network(after).max(1).values
    return paid + DISCOUNT * best_next * (1 - lost)


def learn(network, target_network, optimizer, batch):
    seen, angle, paid, after, lost = batch
    guess = network(seen).gather(1, angle[:, None]).squeeze(1)
    loss = nn.functional.smooth_l1_loss(guess, look_ahead(target_network, paid, after, lost))
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    return loss.item()

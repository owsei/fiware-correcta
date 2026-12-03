import { Routes } from '@angular/router';

export const routes: Routes = [
	{ path: '', pathMatch: 'full', redirectTo: 'orion' },
	{ path: 'orion', loadComponent: () => import('./components/orion-manager/orion-manager').then(m => m.OrionManager) },
	{ path: 'cygnus', loadComponent: () => import('./components/cygnus-subscriptions/cygnus-subscriptions').then(m => m.CygnusSubscriptions) },
];

import { Component, signal, OnInit } from '@angular/core';
import { RouterOutlet, RouterLink } from '@angular/router';
import { NgClass } from '@angular/common';
import { ButtonModule } from 'primeng/button';
import { FiwareService } from './services/fiware.service';
import {environment} from './../environments/environment';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, RouterLink, ButtonModule],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App implements OnInit {

  constructor(private fiware: FiwareService) {}

  ngOnInit(): void {
   
  }






}

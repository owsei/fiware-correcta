import { Component } from '@angular/core';
import { CommonModule, NgClass } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { FiwareService } from '../../services/fiware.service';

@Component({
  selector: 'app-orion-manager',
  standalone: true,
  imports: [CommonModule, FormsModule,NgClass
    
  ],
  templateUrl: './orion-manager.html'
})

export class OrionManager {
 

  constructor(private fiware: FiwareService) {}

  ngOnInit(): void {
    
  }
  
}

import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { FiwareService } from '../../services/fiware.service';

@Component({
  selector: 'app-cygnus-subscriptions',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './cygnus-subscriptions.html'
})
export class CygnusSubscriptions {
  orionBase = 'http://localhost:1026';
  subscriptionPayload = '{\n  "description": "Subscription to send to Cygnus",\n  "subject": {\n    "entities": [ { "idPattern": ".*", "type": "" } ]\n  },\n  "notification": {\n    "http": { "url": "http://cygnus:5050/notify" },\n    "attrsFormat": "legacy"\n  },\n  "throttling": 5\n}';
  result = '';

  constructor(private fiware: FiwareService) {}

  createSubscription() {
    try {
      const body = JSON.parse(this.subscriptionPayload);
      this.fiware.createSubscription(this.orionBase, body).subscribe({ next: res => this.result = JSON.stringify(res), error: err => this.result = err.message });
    } catch (e) {
      this.result = 'Invalid JSON payload';
    }
  }
}
